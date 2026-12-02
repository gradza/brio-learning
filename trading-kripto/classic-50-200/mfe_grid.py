#!/usr/bin/env python3
"""MFE/ATH + grid SL/TP untuk metode klasik 50/200 (tindak lanjut textbook).

Pertanyaan Melatix 24 Nov 08:56 WIB: buy-and-hold lumayan bagus (+18,53%),
jadi masalahnya di exit? Entry-timing cukup oke? Perlu perlonggar SL /
perkecil TP / lepas TP (hold & TP manual)? Cek antara entry dan harga
terakhir (sekarang) pernah ATH dengan kondisi bagaimana — worth it?

Jawaban singkat: YA worth it — ini analisis MFE (max favorable excursion),
alat standar untuk memisahkan kualitas entry vs exit.

Bagian 1 — MFE/MAE: untuk tiap entry golden-cross (EMA 29 + SMA 33),
  max favorable & adverse excursion selama trade (dalam % dan satuan R0),
  hari sampai MFE, dan ATH antara entry dan sekarang.
Bagian 2 — ATH ke "sekarang": deret daily diperpanjang ke 24 Nov 2026 via
  OKX spot 1Dutc (publik). Puncak antara entry dan sekarang, apakah ATH
  baru, retrace setelah puncak (ke sekarang DAN ke 31 Okt 2025 pra-crash).
Bagian 3 — Grid exit pada entry yang SAMA: SL (1x/1,5x/2x/3x/di bawah
  MA200/tanpa SL) x TP (1R/1,5R/2R/3R/tanpa TP) x exit death-cross (ya/tidak),
  + varian trailing (retrace 10/20/30% dari puncak, "TP manual").
  Timeout 90 hari dipertahankan (kecuali varian trailing tanpa timeout).

Data: Binance 1d Jun 2023-Okt 2025 (base; jendela evaluasi Jan 2024-Okt
2025 — TIDAK berubah, supaya apel-ke-apel). Perpanjangan ke sekarang
HANYA untuk analisis ATH/MFE-to-now. Crash 20-21 Nov 2026 ada di dalam
perpanjangan: dicatat dan tidak dijadikan bukti representatif.

Konvensi: R0 = entry - low candle cross (satuan risiko awal). Bila SL
dilebarkan, R aktual = entry - SL aktual; TP = entry + TP_mult x R aktual.
Bila tanpa SL, TP memakai R0 sebagai satuan.
"""
import json
import math
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classic_rules as R

WORKDIR = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(WORKDIR, "data")
EXT_DATA = os.path.join(WORKDIR, "data_okx_ext")
WIB = timezone(timedelta(hours=7))

SYMBOLS = ["BTC", "ETH", "SOL", "XRP", "DOGE", "ADA", "LINK", "AVAX",
           "LTC", "DOT", "NEAR", "ATOM", "UNI", "ARB", "OP"]
START_TS = int(datetime(2024, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
END_TS = int(datetime(2025, 10, 31, 23, 59, 59, tzinfo=timezone.utc).timestamp() * 1000)
LAST_BASE_TS = int(datetime(2025, 10, 31, tzinfo=timezone.utc).timestamp() * 1000)
EXT_FROM_TS = int(datetime(2025, 10, 31, tzinfo=timezone.utc).timestamp() * 1000)
OKX_CANDLES_URL = "https://www.okx.com/api/v5/market/candles"
OKX_HISTORY_URL = "https://www.okx.com/api/v5/market/history-candles"


def http_get(url, params=None):
    qs = "?" + "&".join(f"{k}={v}" for k, v in params.items()) if params else ""
    req = urllib.request.Request(url + qs, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read())


def fetch_okx_extension(symbol):
    """OKX spot 1Dutc candles from 31 Oct 2025 to now (24 Nov 2026).

    Paginates with `after` on /market/history-candles (NOT `before`:
    verified empirically 24 Nov 2026 — OKX ignores `before` here, and
    `after=<ts>` returns records EARLIER than ts, i.e. the next page
    going backward in time). Returns chronological list of
    {ts,o,h,l,c,v,confirm}; last element is the still-open 24 Nov candle
    (confirm '0') whose close = last traded price ("harga terakhir sekarang").
    """
    inst = f"{symbol}-USDT"
    all_rows = []
    after = None
    for _ in range(8):  # ~390 days / 100 per page -> max 4 pages + margin
        params = {"instId": inst, "bar": "1Dutc", "limit": "100"}
        if after is not None:
            params["after"] = str(after)
        d = http_get(OKX_HISTORY_URL, params)
        rows = d.get("data", [])
        if not rows:
            break
        all_rows.extend(rows)
        oldest = int(rows[-1][0])
        if oldest <= EXT_FROM_TS:
            break
        after = oldest
        time.sleep(0.12)
    out = []
    seen = set()
    for row in all_rows:
        ts = int(row[0])
        if ts < EXT_FROM_TS or ts in seen:
            continue
        seen.add(ts)
        out.append({"ts": ts, "o": float(row[1]), "h": float(row[2]),
                    "l": float(row[3]), "c": float(row[4]), "v": float(row[5]),
                    "confirm": row[8]})
    out.sort(key=lambda c: c["ts"])
    return out


def load_base(symbol):
    with open(os.path.join(DATA, f"{symbol}.json")) as f:
        return json.load(f)


def pct(a, b):
    return (b - a) / a * 100.0


def dstr(ts):
    return datetime.fromtimestamp(ts / 1000, WIB).strftime("%Y-%m-%d")


# ------------------------------------------------------------------ MFE / ATH

def mfe_mae_in_trade(cl, entry_idx, close_idx, entry, risk0):
    """MFE/MAE over candles entry_idx+1 .. close_idx (inclusive)."""
    seg = cl[entry_idx + 1: close_idx + 1]
    if not seg:
        return None
    peak_h = max(c["h"] for c in seg)
    trough_l = min(c["l"] for c in seg)
    peak_day = next(c for c in seg if c["h"] == peak_h)
    return {
        "mfe_pct": round((peak_h - entry) / entry * 100, 2),
        "mfe_R": round((peak_h - entry) / risk0, 2) if risk0 > 0 else None,
        "mae_pct": round((trough_l - entry) / entry * 100, 2),
        "mae_R": round((trough_l - entry) / risk0, 2) if risk0 > 0 else None,
        "days_to_mfe": (peak_day["ts"] - cl[entry_idx]["ts"]) // 86400000,
        "mfe_date": dstr(peak_day["ts"]),
    }


def ath_to_now(ext_cl, entry_idx, entry):
    """Peak between entry and now (24 Nov 2026) on the EXTENDED series.

    entry_idx is the index in the base series; the extended series starts
    with the base series, so the index is identical.
    pre_ath = max high before entry day (data from Jun 2023).
    """
    pre = ext_cl[:entry_idx]
    pre_ath = max(c["h"] for c in pre)
    post = ext_cl[entry_idx:]
    peak_c = max(post, key=lambda c: c["h"])
    peak = peak_c["h"]
    now_c = ext_cl[-1]  # partial 24 Nov candle, confirm '0'
    now_price = now_c["c"]
    after = [c for c in post if c["ts"] >= peak_c["ts"]]
    min_low_after = min(c["l"] for c in after)
    oct31 = next((c for c in ext_cl if c["ts"] == LAST_BASE_TS), None)
    return {
        "pre_ath": round(pre_ath, 6),
        "peak": round(peak, 6),
        "peak_date": dstr(peak_c["ts"]),
        "peak_pct_from_entry": round((peak - entry) / entry * 100, 2),
        "days_entry_to_peak": (peak_c["ts"] - ext_cl[entry_idx]["ts"]) // 86400000,
        "new_ath": bool(peak > pre_ath),
        "ath_excess_pct": round((peak - pre_ath) / pre_ath * 100, 2) if peak > pre_ath else None,
        "retrace_after_peak_pct": round((peak - min_low_after) / peak * 100, 2),
        "now_vs_peak_pct": round((now_price - peak) / peak * 100, 2),
        "now_vs_entry_pct": round((now_price - entry) / entry * 100, 2),
        "oct31_vs_peak_pct": round((oct31["c"] - peak) / peak * 100, 2) if oct31 else None,
        "low_after_peak_vs_entry_pct": round((min_low_after - entry) / entry * 100, 2),
        "now_price": round(now_price, 6),
        "now_date": dstr(now_c["ts"]),
        "now_is_partial_candle": now_c.get("confirm") != "1",
    }


# ------------------------------------------------------------------ equity / metrics

def equity_curve(all_candles, trades):
    """Per-symbol equity walk over the window; portfolio = equal-weight mean.

    Same approximation as textbook_backtest.equity_curve_simple: equity
    moves with daily closes while in a trade, locks at the exit price on
    the exit day. Trades closed intra-day at SL/TP lock at that price.
    """
    by_ts = {sym: {c["ts"]: c for c in all_candles[sym]} for sym in SYMBOLS}
    window = sorted(d for d in by_ts[SYMBOLS[0]] if START_TS <= d <= END_TS)
    events = {sym: {} for sym in SYMBOLS}
    for t in trades:
        events[t["symbol"]][t["entry_ts"]] = ("enter", t["entry"])
        events[t["symbol"]][t["close_ts"]] = ("exit", t["close_price"])
    curves = {}
    for sym in SYMBOLS:
        eq, base, entry = 1.0, None, None
        curve = []
        for d in window:
            c = by_ts[sym][d]["c"]
            ev = events[sym].get(d)
            if ev is not None and ev[0] == "enter":
                base, entry = eq, ev[1]
            if base is not None:
                eq = base * c / entry
            if ev is not None and ev[0] == "exit":
                eq = base * ev[1] / entry
                base, entry = None, None
            curve.append(eq)
        curves[sym] = curve
    port = [sum(curves[s][i] for s in SYMBOLS) / len(SYMBOLS) for i in range(len(window))]
    return port


def max_dd_pct(equity):
    peak, mdd = equity[0], 0.0
    for v in equity:
        peak = max(peak, v)
        mdd = max(mdd, (peak - v) / peak * 100.0)
    return round(mdd, 2)


def grid_metrics(trades, all_candles):
    n = len(trades)
    if n == 0:
        return {"trades": 0}
    rets = [t["return_pct"] for t in trades]
    wins = [r for r in rets if r > 0]
    losses = [r for r in rets if r < 0]
    mean = sum(rets) / n
    var = sum((r - mean) ** 2 for r in rets) / max(n - 1, 1) if n > 1 else 0.0
    se = math.sqrt(var / n) if n > 1 else None
    gross_win, gross_loss = sum(wins), -sum(losses)
    port = equity_curve(all_candles, trades)
    reasons = {}
    for t in trades:
        reasons[t["close_reason"]] = reasons.get(t["close_reason"], 0) + 1
    return {
        "trades": n,
        "wins": len(wins),
        "win_rate_pct": round(len(wins) / n * 100, 2),
        "avg_return_pct": round(mean, 4),
        "se_avg_return_pct": round(se, 4) if se is not None else None,
        "z_vs_0": round(mean / se, 2) if se else None,
        "ci95_low_pct": round(mean - 1.96 * se, 4) if se else None,
        "ci95_high_pct": round(mean + 1.96 * se, 4) if se else None,
        "total_return_sum_pct": round(sum(rets), 2),
        "compounded_portfolio_return_pct": round((port[-1] - 1) * 100, 2),
        "profit_factor": round(gross_win / gross_loss, 3) if gross_loss > 0 else None,
        "max_drawdown_pct": max_dd_pct(port),
        "avg_hold_days": round(sum(t["days_held"] for t in trades) / n, 2),
        "best_trade_pct": round(max(rets), 2),
        "worst_trade_pct": round(min(rets), 2),
        "fee_adj_avg_return_pct_0.1": round(mean - 0.1, 4),
        "close_reasons": reasons,
    }


# ------------------------------------------------------------------ grid simulation

def simulate_grid(all_candles, kind, sl_mode, tp_mult, dc_exit, timeout_days,
                  trailing_pct):
    """One grid combo on the SAME golden-cross entries as the baseline.

    sl_mode: '1x'|'1.5x'|'2x'|'3x' (SL = entry - mult*R0), 'ma200'
             (SL = MA200 on entry day, fallback 1x if >= entry), 'none'.
    tp_mult: 1|1.5|2|3|None (TP = entry + tp_mult * R_actual; R0 if no SL).
    dc_exit: exit at close on a death-cross day.
    timeout_days: 90|None.
    trailing_pct: None|10|20|30 — exit at close when close retraces X%
             from the highest close since entry ("TP manual").
    Exit order per day (from the day after entry): SL, TP (SL wins ties),
    trailing, death-cross, timeout. Leftover open at end of base data is
    closed at the last close (reason end_of_data), same as classic_backtest.
    """
    mas = {}
    by_ts = {}
    idx_of = {}
    by_date = {}
    for sym, cl in all_candles.items():
        closes = [c["c"] for c in cl]
        mas[sym] = R.compute_mas(closes, kind)
        by_ts[sym] = {c["ts"]: c for c in cl}
        idx_of[sym] = {c["ts"]: i for i, c in enumerate(cl)}
        for i, c in enumerate(cl):
            by_date.setdefault(c["ts"], {})[sym] = (cl, i)
    dates = sorted(by_date.keys())
    sl_mult = {"1x": 1.0, "1.5x": 1.5, "2x": 2.0, "3x": 3.0}.get(sl_mode)
    trades = []
    open_pos = []
    n_signals = 0
    n_ma200_fallback = 0
    for d in dates:
        # 1) exits for open positions using today's candle
        still_open = []
        for p in open_pos:
            today = by_ts[p["symbol"]].get(d)
            if today is None:
                still_open.append(p)
                continue
            idx = idx_of[p["symbol"]][d]
            days_held = (d - p["entry_ts"]) // 86400000
            # trailing peak (closes only, incl. today) before the check
            if trailing_pct is not None:
                p["peak_close"] = max(p["peak_close"], today["c"])
            exit_px, reason = None, None
            if p["sl"] is not None and today["l"] <= p["sl"]:
                exit_px, reason = p["sl"], "sl"
            elif p["tp"] is not None and today["h"] >= p["tp"]:
                exit_px, reason = p["tp"], "tp"
            elif (trailing_pct is not None
                    and today["c"] <= p["peak_close"] * (1 - trailing_pct / 100.0)):
                exit_px, reason = today["c"], f"trailing_{trailing_pct}pct"
            elif dc_exit and R.cross_on_day(mas[p["symbol"]][0],
                                            mas[p["symbol"]][1], idx) == "death":
                exit_px, reason = today["c"], "death_cross"
            elif timeout_days is not None and days_held >= timeout_days:
                exit_px, reason = today["c"], f"timeout_{timeout_days}d"
            if exit_px is None:
                still_open.append(p)
                continue
            trades.append({**p, "close_ts": d, "close_reason": reason,
                           "close_price": exit_px,
                           "return_pct": round((exit_px - p["entry"]) / p["entry"] * 100, 4),
                           "days_held": days_held})
        open_pos = still_open

        # 2) new entries: golden cross on today's close (window only)
        if not (START_TS <= d <= END_TS):
            continue
        for sym, (cl, i) in by_date[d].items():
            if R.cross_on_day(mas[sym][0], mas[sym][1], i) != "golden":
                continue
            n_signals += 1
            if any(p["symbol"] == sym for p in open_pos):
                continue
            lv = R.compute_levels(cl[i], tp_mult=2.0)  # R0 from cross candle
            if lv is None:
                continue
            r0 = lv["risk"]
            entry = lv["entry"]
            if sl_mode == "ma200":
                sl = mas[sym][1][i]
                if sl is None or sl >= entry:
                    sl = entry - r0
                    n_ma200_fallback += 1
            elif sl_mode == "none":
                sl = None
            else:
                sl = entry - sl_mult * r0
            r_actual = (entry - sl) if sl is not None else r0
            tp = entry + tp_mult * r_actual if tp_mult is not None else None
            open_pos.append({"symbol": sym, "entry_ts": d, "entry_idx": i,
                             "entry": entry, "sl": sl, "tp": tp,
                             "risk0": r0, "risk_pct": lv["risk_pct"],
                             "sl_mode": sl_mode, "tp_mult": tp_mult,
                             "peak_close": entry, "status": "open",
                             "ma50": mas[sym][0][i], "ma200": mas[sym][1][i]})
    last_d = dates[-1]
    for p in open_pos:
        last = all_candles[p["symbol"]][-1]
        trades.append({**p, "close_ts": last_d, "close_reason": "end_of_data",
                       "close_price": last["c"],
                       "return_pct": round((last["c"] - p["entry"]) / p["entry"] * 100, 4),
                       "days_held": (last_d - p["entry_ts"]) // 86400000})
    return trades, n_signals, n_ma200_fallback


# ------------------------------------------------------------------ main

def load_json(name):
    with open(os.path.join(WORKDIR, name)) as f:
        return json.load(f)


def main():
    print("[mg] loading Binance 1d base Jun 2023 - Oct 2025 ...")
    base = {}
    for sym in SYMBOLS:
        cl = load_base(sym)
        assert all(c["ts"] % 86400000 == 0 for c in cl), f"alignment FAIL {sym}"
        base[sym] = cl
    print(f"[mg] base OK: 15 symbols x {len(base['BTC'])} candles, "
          f"last {dstr(base['BTC'][-1]['ts'])}")

    # ---- extension to now via OKX spot 1Dutc (ATH analysis only)
    print("[mg] fetching OKX spot 1Dutc extension Nov 2025 -> 24 Nov 2026 ...")
    os.makedirs(EXT_DATA, exist_ok=True)
    ext = {}
    ext_ok = {}
    for sym in SYMBOLS:
        try:
            rows = fetch_okx_extension(sym)
            with open(os.path.join(EXT_DATA, f"{sym}.json"), "w") as f:
                json.dump(rows, f, indent=1)
            ext[sym] = rows
            ext_ok[sym] = len(rows) > 0
            print(f"[mg] {sym}: {len(rows)} OKX candles "
                  f"({dstr(rows[0]['ts'])} .. {dstr(rows[-1]['ts'])}, "
                  f"last confirm={rows[-1]['confirm']}, close={rows[-1]['c']})")
        except Exception as e:  # noqa: BLE001 - extension is optional
            print(f"[mg] {sym}: OKX fetch FAILED ({e}) — ATH analysis skipped for it")
            ext[sym] = []
            ext_ok[sym] = False
    # continuity check: OKX 31 Oct 2025 close vs Binance 31 Oct 2025 close
    print("[mg] continuity check (OKX 31 Oct 2025 close vs Binance):")
    for sym in SYMBOLS:
        okx_oct31 = next((c for c in ext.get(sym, []) if c["ts"] == LAST_BASE_TS), None)
        if okx_oct31:
            diff = (okx_oct31["c"] - base[sym][-1]["c"]) / base[sym][-1]["c"] * 100
            print(f"  {sym}: Binance {base[sym][-1]['c']:.6g} vs OKX {okx_oct31['c']:.6g} "
                  f"diff {diff:+.3f}%")
    # extended series = base + OKX rows after the last base ts
    ext_series = {}
    for sym in SYMBOLS:
        merged = list(base[sym])
        seen = {c["ts"] for c in merged}
        for c in ext.get(sym, []):
            if c["ts"] > LAST_BASE_TS and c["ts"] not in seen:
                merged.append(c)
                seen.add(c["ts"])
        merged.sort(key=lambda c: c["ts"])
        ext_series[sym] = merged

    # ---- Part 1: MFE/MAE + ATH per entry
    print("[mg] Part 1: MFE/MAE + ATH ...")
    mfe_results = {}
    for kind, sltp_file, tb_file, tb_open_file in [
            ("ema", "backtest_trades_ema50_200.json",
             "backtest_textbook_trades_ema50_200_textbook.json",
             "backtest_textbook_open_ema50_200_textbook.json"),
            ("sma", "backtest_trades_sma50_200.json",
             "backtest_textbook_trades_sma50_200_textbook.json",
             "backtest_textbook_open_sma50_200_textbook.json")]:
        sltp_trades = load_json(sltp_file)
        tb_trades = load_json(tb_file)
        tb_open = load_json(tb_open_file)
        rows = []
        for label, tlist, use_close in [("sltp", sltp_trades, True),
                                        ("textbook", tb_trades, True),
                                        ("textbook_open", tb_open, False)]:
            for t in tlist:
                sym = t["symbol"]
                cl = base[sym]
                eidx = t["entry_idx"]
                r0 = t["entry"] - cl[eidx]["l"]
                if use_close:
                    cidx = next(i for i, c in enumerate(cl) if c["ts"] == t["close_ts"])
                else:
                    cidx = len(cl) - 1  # open at end of base data
                mfe = mfe_mae_in_trade(cl, eidx, cidx, t["entry"], r0)
                ath = None
                if ext_ok.get(sym):
                    ath = ath_to_now(ext_series[sym], eidx, t["entry"])
                rows.append({"variant": kind, "trade_set": label, "symbol": sym,
                             "entry_date": dstr(t["entry_ts"]),
                             "entry": t["entry"], "risk0_pct": round(r0 / t["entry"] * 100, 2),
                             "close_reason": t.get("close_reason", "open"),
                             "days_held": t["days_held"], **(mfe or {}),
                             "ath": ath})
        mfe_results[kind] = rows
        print(f"[mg] {kind}: {len(rows)} trade-rows "
              f"(sltp {len(sltp_trades)}, textbook {len(tb_trades)}, open {len(tb_open)})")
        for r in rows:
            a = r["ath"]
            ath_s = (f"ATH peak {a['peak_pct_from_entry']:+.1f}% {a['peak_date']} "
                     f"newATH={a['new_ath']} retrace {a['retrace_after_peak_pct']:.1f}% "
                     f"now {a['now_vs_entry_pct']:+.1f}%") if a else "ATH n/a"
            print(f"  {r['trade_set']:>13} {r['symbol']:>4} {r['entry_date']} "
                  f"MFE {r.get('mfe_pct')}%, {r.get('mfe_R')}R "
                  f"MAE {r.get('mae_pct')}%, {r.get('mae_R')}R "
                  f"({r.get('days_to_mfe')}d) | {ath_s}")
    with open(os.path.join(WORKDIR, "backtest_mfe_ath_results.json"), "w") as f:
        json.dump(mfe_results, f, indent=1)

    # ---- Part 3: exit grid on the same entries
    print("[mg] Part 3: exit grid ...")
    grid = {}
    # baseline reproduction check first
    base_trades, _, _ = simulate_grid(base, "ema", "1x", 2.0, True, 90, None)
    bm = grid_metrics(base_trades, base)
    print(f"[mg] REPRO baseline EMA SL1x/TP2R/DC/90d: {bm['trades']} trades, "
          f"avg {bm['avg_return_pct']}%/trade (harus 29 trade, +3.61%)")
    assert bm["trades"] == 29, "baseline trade count mismatch!"
    assert abs(bm["avg_return_pct"] - 3.61) < 0.05, "baseline avg mismatch!"

    combos = []
    for sl_mode in ["1x", "1.5x", "2x", "3x", "ma200", "none"]:
        for tp_mult in [1.0, 1.5, 2.0, 3.0, None]:
            for dc_exit in [True, False]:
                combos.append((sl_mode, tp_mult, dc_exit, 90, None))
    trail_combos = []
    for sl_mode in ["1x", "none"]:
        for trail in [10, 20, 30]:
            for dc_exit in [True, False]:
                for timeout in [90, None]:
                    trail_combos.append((sl_mode, None, dc_exit, timeout, trail))
    for kind in ["ema", "sma"]:
        grid[kind] = []
        for (sl_mode, tp_mult, dc_exit, timeout, trail) in combos + trail_combos:
            trades, n_sig, n_fb = simulate_grid(base, kind, sl_mode, tp_mult,
                                                dc_exit, timeout, trail)
            m = grid_metrics(trades, base)
            m.update({"kind": kind, "sl_mode": sl_mode, "tp_mult": tp_mult,
                      "dc_exit": dc_exit, "timeout_days": timeout,
                      "trailing_pct": trail, "signals": n_sig,
                      "ma200_fallbacks": n_fb})
            grid[kind].append(m)
        print(f"[mg] {kind}: {len(grid[kind])} combos done")
    with open(os.path.join(WORKDIR, "backtest_mfe_grid_results.json"), "w") as f:
        json.dump(grid, f, indent=1)

    # ---- ranking
    for kind in ["ema", "sma"]:
        rows = grid[kind]
        by_avg = sorted(rows, key=lambda r: r["avg_return_pct"], reverse=True)
        by_comp = sorted(rows, key=lambda r: r["compounded_portfolio_return_pct"],
                         reverse=True)
        print(f"\n[mg] === {kind.upper()} TOP 5 by avg return/trade ===")
        for r in by_avg[:5]:
            print(f"  SL {r['sl_mode']:>5} TP {str(r['tp_mult']):>4} DC {str(r['dc_exit']):>5} "
                  f"trail {str(r['trailing_pct']):>4} TO {str(r['timeout_days']):>4}: "
                  f"n={r['trades']} win {r['win_rate_pct']}% avg {r['avg_return_pct']:+.2f}% "
                  f"total {r['total_return_sum_pct']:+.1f}% comp {r['compounded_portfolio_return_pct']:+.2f}% "
                  f"PF {r['profit_factor']} MDD {r['max_drawdown_pct']}% hold {r['avg_hold_days']}d")
        print(f"[mg] === {kind.upper()} TOP 5 by compounded portfolio return ===")
        for r in by_comp[:5]:
            print(f"  SL {r['sl_mode']:>5} TP {str(r['tp_mult']):>4} DC {str(r['dc_exit']):>5} "
                  f"trail {str(r['trailing_pct']):>4} TO {str(r['timeout_days']):>4}: "
                  f"n={r['trades']} win {r['win_rate_pct']}% avg {r['avg_return_pct']:+.2f}% "
                  f"total {r['total_return_sum_pct']:+.1f}% comp {r['compounded_portfolio_return_pct']:+.2f}% "
                  f"PF {r['profit_factor']} MDD {r['max_drawdown_pct']}% hold {r['avg_hold_days']}d")
    print("[mg] DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
