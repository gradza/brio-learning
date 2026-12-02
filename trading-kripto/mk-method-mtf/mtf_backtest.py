#!/usr/bin/env python3
"""Backtest varian tandingan MK-Method: LTF 15M dipandu MTF EMA 50.

Apples-to-apples dengan varian screened dasar (lihat
../mk-method/BACKTEST-REPORT.md dan screened_backtest.py):
  - Jendela Jan-Okt 2025, 15 simbol yang sama, klines Binance UM 15M yang
    sama (data.binance.vision, dibaca dari ../mk-method/data/klines/).
  - Screening: top-3 gainers (long) / bottom-3 losers (short) harian +
    vol 24j > $5M.
  - Entry 15M: vol=mult 1.5x-prev, avoid=on; entry di close candle sinyal;
    exit sentuhan pertama TP1 (2R) atau SL, SL menang bila seri di satu
    candle; timeout 48j (192 candle) close di market; satu posisi per simbol.
  - Satu-satunya perbedaan: filter MTF — LONG hanya bila close candle MTF
    terakhir yang sudah close penuh di atas EMA 50 MTF; SHORT hanya bila
    di bawah. Varian A: MTF 1H. Varian B: MTF 4H.

Script ini juga menghitung-ulang BASE (tanpa filter MTF) di jalur kode yang
sama sebagai cek konsistensi — angkanya harus sama dengan laporan dasar
(3.845 trade, win 38,73%, avg +0,162R, PF 1,264, MDD ~96R).
"""
import json
import math
import os
import statistics
import sys
from datetime import datetime, timezone

MK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mk-method")
sys.path.insert(0, os.path.abspath(MK))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mk_rules as R
import backtest as B
import screened_backtest as SB

WORKDIR = os.path.dirname(os.path.abspath(__file__))
MTF_PERIOD = 50


def resample_4h(candles15):
    """Resample chronological 15m candles into 4h candles (16 x 15m)."""
    out = []
    for k in range(0, len(candles15) - 15, 16):
        grp = candles15[k:k + 16]
        if grp[0]["ts"] % 14400000 != 0:
            continue
        out.append({
            "ts": grp[0]["ts"], "o": grp[0]["o"], "h": max(x["h"] for x in grp),
            "l": min(x["l"] for x in grp), "c": grp[-1]["c"],
            "v": sum(x["v"] for x in grp),
        })
    return out


def mtf_index_map(candles15, htf, period_ms):
    """For each 15m candle, index of the last MTF candle whose close time
    (ts + period_ms) is <= the 15m candle's close time (ts + 900000).
    -1 when no MTF candle has closed yet."""
    out = []
    p = -1
    for c in candles15:
        end = c["ts"] + 900000
        while p + 1 < len(htf) and htf[p + 1]["ts"] + period_ms <= end:
            p += 1
        out.append(p)
    return out


def fee_adjusted(trades, fee_pct):
    """avg R after a round-trip fee of fee_pct (% of notional per trade).
    Same formula as ../mk-method/fee_screened.py: cost in R = fee / risk_pct."""
    adj = []
    for t in trades:
        rp = abs(t["entry"] - t["sl"]) / t["entry"] * 100.0
        adj.append(t["outcome_R"] - fee_pct / rp)
    return statistics.mean(adj) if adj else None


def se_avg(trades):
    """Standard error of avg R + distance from zero in SEs."""
    if len(trades) < 2:
        return None, None
    vals = [t["outcome_R"] for t in trades]
    se = statistics.stdev(vals) / math.sqrt(len(vals))
    return round(se, 4), round(statistics.mean(vals) / se, 2) if se else None


def extra_stats(trades):
    rps = [abs(t["entry"] - t["sl"]) / t["entry"] * 100.0 for t in trades]
    holds = [(t["exit_ts"] - t["entry_ts"]) / 900000 for t in trades]
    return {
        "risk_pct_mean": round(statistics.mean(rps), 3) if rps else None,
        "risk_pct_median": round(statistics.median(rps), 3) if rps else None,
        "hold_candles_mean": round(statistics.mean(holds), 1) if holds else None,
        "hold_hours_mean": round(statistics.mean(holds) * 0.25, 1) if holds else None,
        "fee_002_avg_R": round(fee_adjusted(trades, 0.02), 3) if trades else None,
        "fee_004_avg_R": round(fee_adjusted(trades, 0.04), 3) if trades else None,
        "fee_005_avg_R": round(fee_adjusted(trades, 0.05), 3) if trades else None,
    }


def main():
    print("[mtf-backtest] loading klines with quote volume...")
    data, stats = {}, {}
    for sym in B.SYMBOLS:
        data[sym] = SB.load_symbol_qv(sym)
        stats[sym] = SB.daily_stats(data[sym])
    dates = sorted({d for s in stats.values() for d in s})
    print(f"[mtf-backtest] {len(dates)} days, {len(B.SYMBOLS)} symbols")

    # daily allowed directions (identical to screened_backtest.py)
    allowed = {}
    for d in dates:
        ranked = sorted(
            [(stats[s][d]["chg_pct"], s) for s in B.SYMBOLS if d in stats[s]],
            reverse=True)
        top3 = {s for _, s in ranked[:3]}
        bot3 = {s for _, s in ranked[-3:]}
        for s in B.SYMBOLS:
            vol_ok = d in stats[s] and stats[s][d]["qv"] > 5_000_000
            allowed[(s, d)] = {"long": vol_ok and s in top3,
                               "short": vol_ok and s in bot3}

    print("[mtf-backtest] computing indicators + signal events...")
    events = {}  # sym -> list of events with mtf flags
    for sym in B.SYMBOLS:
        candles = data[sym]
        closes = [c["c"] for c in candles]
        ema21 = R.ema(closes)
        atr14 = R.atr(candles)
        h1 = R.resample_1h(candles)
        h1_ema50 = R.ema([c["c"] for c in h1], MTF_PERIOD)
        h4 = resample_4h(candles)
        h4_ema50 = R.ema([c["c"] for c in h4], MTF_PERIOD)
        map1h = mtf_index_map(candles, h1, 3600000)
        map4h = mtf_index_map(candles, h4, 14400000)
        print(f"  {sym}: {len(candles)} 15m, {len(h1)} 1h, {len(h4)} 4h candles")
        ev_list = []
        for i in range(21, len(candles)):
            d = datetime.fromtimestamp(candles[i]["ts"] / 1000,
                                       timezone.utc).date().isoformat()
            for direction in ("long", "short"):
                if not allowed[(sym, d)][direction]:
                    continue
                ev = R.evaluate(candles, i, direction, ema21, atr14,
                                vol_mode="mult", avoid_on=True)
                if not ev["passed"]:
                    continue
                lv = R.compute_levels(candles, i, direction, ema21)
                # MTF filter: last fully-closed MTF candle vs its EMA 50
                mtf1, mtf4 = None, None
                hi = map1h[i]
                if hi >= 0 and h1_ema50[hi] is not None:
                    mtf1 = (h1[hi]["c"] > h1_ema50[hi] if direction == "long"
                            else h1[hi]["c"] < h1_ema50[hi])
                h4i = map4h[i]
                if h4i >= 0 and h4_ema50[h4i] is not None:
                    mtf4 = (h4[h4i]["c"] > h4_ema50[h4i] if direction == "long"
                            else h4[h4i]["c"] < h4_ema50[h4i])
                ev_list.append({"symbol": sym, "i": i, "direction": direction,
                                "entry": lv["entry"], "sl": lv["sl"],
                                "tp1": lv["tp1"], "risk": lv["risk"],
                                "mtf1h_ok": mtf1, "mtf4h_ok": mtf4})
        events[sym] = ev_list
        print(f"  {sym}: {len(ev_list)} screened signal events")

    variants = {
        "BASE screened (acuan)": lambda e: True,
        "MTF-1H-EMA50": lambda e: e["mtf1h_ok"] is True,
        "MTF-4H-EMA50": lambda e: e["mtf4h_ok"] is True,
    }
    results = {}
    print("[mtf-backtest] simulating 3 variants...")
    for name, filt in variants.items():
        all_trades, per_symbol = [], {}
        for sym in B.SYMBOLS:
            evs = [e for e in events[sym] if filt(e)]
            tr = B.simulate_events(evs, data[sym])
            per_symbol[sym] = len(tr)
            all_trades.extend(tr)
        m = B.metrics(all_trades)
        se, z = se_avg(all_trades)
        ex = extra_stats(all_trades)
        results[name] = {**m, "se_avg_R": se, "z_vs_zero": z, **ex,
                         "per_symbol_trades": per_symbol}
        print(f"  {name}: {m['trades']} trades, win {m['win_rate']}%, "
              f"avg {m['avg_R']}R (SE {se}, z {z}), PF {m['profit_factor']}, "
              f"MDD {m['max_drawdown_R']}R, total {m['total_R']}R")
        print(f"           fee 0.02% -> {ex['fee_002_avg_R']}R | "
              f"0.04% -> {ex['fee_004_avg_R']}R | 0.05% -> {ex['fee_005_avg_R']}R | "
              f"risk/trade {ex['risk_pct_mean']}% | hold {ex['hold_hours_mean']}h")
        print(f"           per-symbol: {per_symbol}")
        fname = name.lower().replace(" ", "_").replace("(", "").replace(")", "")
        with open(os.path.join(WORKDIR, f"backtest_{fname}.json"), "w") as f:
            json.dump({"variant": name, "metrics": results[name],
                       "trades": all_trades}, f)

    with open(os.path.join(WORKDIR, "backtest_results.json"), "w") as f:
        json.dump({"window": "2025-01-01..2025-10-31", "tf": "15m",
                   "source": "Binance UM klines, data.binance.vision (shared with ../mk-method)",
                   "symbols": B.SYMBOLS,
                   "base_reference": "screened avoid=on: 3845 trades, win 38.73%, "
                                     "avg +0.162R, PF 1.264, MDD ~96R, fee 0.02% -> +0.066R",
                   "results": results}, f, indent=1)
    print("[mtf-backtest] results saved to backtest_results.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
