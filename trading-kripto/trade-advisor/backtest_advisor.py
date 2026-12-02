#!/usr/bin/env python3
"""Backtest Brio Trade Advisor (Fase 1) vs baseline MK-method screened.

Window: 1 Jan - 31 Oct 2025, Binance UM 15M klines (data.binance.vision),
15 simbol yang sama dengan backtest MK-method. Screening IDENTIK dengan
screened_backtest.py: per hari UTC, hanya top-3 gainers (long) / bottom-3
losers (short) dari 15 simbol + quote volume harian > $5M.

Trade model IDENTIK dengan backtest.py (agar perbandingan apel-ke-apel):
  entry = close candle sinyal; SL/TP1 dari engine; exit sentuhan pertama
  TP1 (2R) atau SL (SL menang bila sama-sama kena dalam satu candle);
  tidak kena dalam 48 jam (192 candle) -> close di market; satu posisi
  terbuka per simbol; sinyal selama posisi terbuka dilewati.

Varian yang diuji:
  baseline  — engine MK saja (tanpa gate advisor). Kontrol; harus mereproduksi
              screened_backtest avoid=on: ~3.845 trade, win ~38,7%,
              avg +0,162R, PF 1,264.
  advisor3  — engine MK + konfluensi >= 3/5 + gate HTF 1H+4H EMA50 + R:R >= 1,5.
  advisor4  — sama dengan konfluensi >= 4/5 (lebih ketat).

Perbedaan vs forward test live: backtest TIDAK memodelkan kondisi fill limit
(entry diasumsikan terisi di close sinyal) — hasil sedikit optimistis, sama
seperti baseline, jadi perbandingannya tetap adil.

Aturan 30 trade: varian dengan < 30 closed trade = opini, bukan sistem.
Data crash 20-21 Nov 2026 di luar jendela (tidak relevan).

Output: backtest_advisor_results.json (ringkasan + per-simbol) dan
BACKTEST-REPORT.md. Trade list lengkap TIDAK disimpan di JSON ringkasan
(agar file tetap kecil); hitung ulang dari script bila perlu daftar trade.
"""
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "mk-method"))
import mk_rules as R  # noqa: E402
import backtest as B  # noqa: E402
import screened_backtest as SB  # noqa: E402
import analysis as A  # noqa: E402
import context as CX  # noqa: E402
import engine_mk  # noqa: E402

WORKDIR = os.path.dirname(os.path.abspath(__file__))


def main():
    print("[bt-advisor] loading klines (Binance UM archive, Jan-Oct 2025)...")
    data, stats = {}, {}
    for sym in B.SYMBOLS:
        data[sym] = SB.load_symbol_qv(sym)
        stats[sym] = SB.daily_stats(data[sym])
        print("  %s: %d candles" % (sym, len(data[sym])))
    dates = sorted({d for s in stats.values() for d in s})
    print("[bt-advisor] %d days, %d symbols" % (len(dates), len(B.SYMBOLS)))

    # daily allowed directions (identik screened_backtest.py)
    allowed = {}
    for d in dates:
        ranked = sorted([(stats[s][d]["chg_pct"], s) for s in B.SYMBOLS if d in stats[s]],
                        reverse=True)
        top3 = {s for _, s in ranked[:3]}
        bot3 = {s for _, s in ranked[-3:]}
        for s in B.SYMBOLS:
            vol_ok = d in stats[s] and stats[s][d]["qv"] > 5_000_000
            allowed[(s, d)] = {"long": vol_ok and s in top3,
                               "short": vol_ok and s in bot3}

    # precompute per symbol: indicators + HTF resamples + index maps
    print("[bt-advisor] precomputing indicators + HTF maps...")
    pres = {}
    for sym in B.SYMBOLS:
        candles = data[sym]
        c1h = A.resample(candles, 60)
        c4h = A.resample(candles, 240)
        pre = CX.precompute(candles, c1h, c4h)
        # strip quote-volume key (not needed downstream; keeps dicts uniform)
        pres[sym] = pre
        print("  %s: %d 15M, %d 1H, %d 4H" % (sym, len(candles), len(c1h), len(c4h)))

    variants = {"baseline": None, "advisor3": 3, "advisor4": 4}
    events = {name: {sym: [] for sym in B.SYMBOLS} for name in variants}
    checked_signals = 0

    print("[bt-advisor] scanning for signals (engine MK + advisor gates)...")
    for sym in B.SYMBOLS:
        candles = data[sym]
        pre = pres[sym]
        for i in range(250, len(candles)):
            d = datetime.fromtimestamp(candles[i]["ts"] / 1000,
                                       timezone.utc).date().isoformat()
            for direction in ("long", "short"):
                if not allowed[(sym, d)][direction]:
                    continue
                # cheap engine pre-check FIRST (O(1)); full ctx (FVG/structure
                # scans) only when the engine passes — otherwise the loop
                # would be far too slow over ~29k candles x 15 symbols.
                ev0 = R.evaluate(candles, i, direction, pre["ema21"],
                                 pre["atr14"], vol_mode="mult", avoid_on=True)
                if not ev0["passed"]:
                    continue
                ctx = CX.build_context(candles, i, pre)
                sig = engine_mk.generate_signal(candles, i, direction, ctx)
                if sig is None:
                    continue
                checked_signals += 1
                ev = {"symbol": sym, "i": i, "direction": direction,
                      "entry": sig["entry"], "sl": sig["sl"],
                      "tp1": sig["tp1"], "risk": sig["risk"]}
                events["baseline"][sym].append(ev)
                for name, min_conf in (("advisor3", 3), ("advisor4", 4)):
                    import confluence as C
                    conf = C.score(candles, i, direction, ctx, sig["metrics"])
                    gates = C.apply_gates(sig, conf, ctx["htf1h"], ctx["htf4h"],
                                          min_conf=min_conf)
                    if gates["passed"]:
                        events[name][sym].append(ev)
        print("  %s done (baseline events: %d, advisor3: %d, advisor4: %d)"
              % (sym, len(events["baseline"][sym]), len(events["advisor3"][sym]),
                 len(events["advisor4"][sym])))

    print("[bt-advisor] simulating (model trade identik backtest.py)...")
    results = {}
    for name in variants:
        all_trades, per_symbol = [], {}
        for sym in B.SYMBOLS:
            tr = B.simulate_events(events[name][sym], data[sym])
            per_symbol[sym] = len(tr)
            all_trades.extend(tr)
        m = B.metrics(all_trades)
        results[name] = {**m, "per_symbol_trades": per_symbol}
        print("  %-9s: %s trades, win %s%%, avg %sR, PF %s, MDD %sR, total %sR"
              % (name, m["trades"], m["win_rate"], m["avg_R"],
                 m["profit_factor"], m["max_drawdown_R"], m["total_R"]))

    out = {"window": "2025-01-01..2025-10-31", "tf": "15m",
           "source": "Binance UM klines, data.binance.vision",
           "symbols": B.SYMBOLS,
           "screening": "top3 gainers (long) / bottom3 losers (short) per hari UTC + qv > $5M",
           "engine": "mk-method interim (vol mult 1.5x, avoid on)",
           "trade_model": "entry=close sinyal, TP1 2R, SL engine, timeout 48h, 1 posisi/simbol",
           "engine_pass_signals_screened": checked_signals,
           "results": results}
    with open(os.path.join(WORKDIR, "backtest_advisor_results.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("[bt-advisor] results saved to backtest_advisor_results.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
