#!/usr/bin/env python3
"""Bagian B: analisis puncak-sebelum-SL dari backtest Jan-Okt 2025.

6 koin: BTC (1), ETH (2), LINK (16), JUP (79), PYTH (107), GRT (153)
(rank CoinGecko top-200, 23 Nov 2026; SOL tidak dipakai — mengekor BTC).

Dua sumber trade SL:
  (1) SCREENED (tersimpan): method #1 backtest_screened_avoid_on.json,
      method #2 backtest_mtf-1h-ema50.json — hanya BTC/ETH/LINK yang
      tercakup (universe backtest lama = 15 simbol top).
  (2) UNSCREENED replay (engine sama persis: vol=mult 1.5x, avoid=on,
      SL/TP1 2R, SL menang seri, timeout 48j, 1 posisi/simbol) untuk
      keenam koin, kedua varian (#1 tanpa filter MTF; #2 + MTF 1H EMA50).
      Screening tidak bisa direplikasi untuk tier 51-200 (butuh universe
      harian penuh) — dicatat sebagai caveat; (1) vs (2) pada BTC/ETH/LINK
      dipakai untuk menguji apakah screening mengubah gambaran.

Untuk tiap trade SL: puncak high & puncak close setelah entry (dalam R
dan %), candle ke puncak, apakah candle puncak rejection-wick (>=40%
wick sisi trade), apakah ada close kembali melewati EMA21 sebelum SL,
dan return BTC pada jendela entry->exit (konteks "ikut BTC").
"""
import json
import os
import statistics
import sys

MK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, MK)
import mk_rules as R
import backtest as B

WORKDIR = MK
COINS = ["BTC", "ETH", "LINK", "JUP", "PYTH", "GRT"]
MAX_HOLD = 192


def mtf_index_map(candles15, htf, period_ms):
    out, p = [], -1
    for c in candles15:
        end = c["ts"] + 900000
        while p + 1 < len(htf) and htf[p + 1]["ts"] + period_ms <= end:
            p += 1
        out.append(p)
    return out


def simulate_with_peaks(events, candles, ema21, btc_close_by_ts):
    """Mirror B.simulate_events, plus peak tracking per trade."""
    trades, last_exit_idx = [], -1
    ts_to_idx = {c["ts"]: i for i, c in enumerate(candles)}
    for ev in events:
        i = ev["i"]
        if i <= last_exit_idx:
            continue
        if i + MAX_HOLD >= len(candles):
            continue
        entry, sl, tp1, risk = ev["entry"], ev["sl"], ev["tp1"], ev["risk"]
        direction = ev["direction"]
        outcome, reason, exit_idx, exit_price = None, None, None, None
        for j in range(i + 1, i + MAX_HOLD + 1):
            c = candles[j]
            if direction == "long":
                sl_hit, tp_hit = c["l"] <= sl, c["h"] >= tp1
            else:
                sl_hit, tp_hit = c["h"] >= sl, c["l"] <= tp1
            if sl_hit and tp_hit:
                outcome, reason = -1.0, "sl"
                exit_idx, exit_price = j, sl
                break
            if sl_hit:
                outcome, reason = -1.0, "sl"
                exit_idx, exit_price = j, sl
                break
            if tp_hit:
                outcome, reason = 2.0, "tp1"
                exit_idx, exit_price = j, tp1
                break
        if outcome is None:
            c = candles[i + MAX_HOLD]
            exit_idx, exit_price = i + MAX_HOLD, c["c"]
            signed = ((c["c"] - entry) / risk if direction == "long"
                      else (entry - c["c"]) / risk)
            outcome, reason = round(signed, 4), "timeout_48h"
        last_exit_idx = exit_idx
        tr = {"symbol": ev["symbol"], "direction": direction,
              "entry_ts": candles[i]["ts"], "entry": entry,
              "sl": sl, "tp1": tp1, "risk": risk,
              "exit_ts": candles[exit_idx]["ts"],
              "exit_price": exit_price, "outcome_R": outcome,
              "reason": reason, "entry_i": i, "exit_i": exit_idx}
        # ---- peak analysis over candles i+1 .. exit_idx ----
        win = candles[i + 1:exit_idx + 1]
        if direction == "long":
            pk_h = max(win, key=lambda c: c["h"])
            pk_c = max(win, key=lambda c: c["c"])
            peak_R = (pk_h["h"] - entry) / risk
            peak_close_R = (pk_c["c"] - entry) / risk
            pr = pk_h["h"] - pk_h["l"]
            wick = (pk_h["h"] - pk_h["c"]) / pr if pr > 0 else 0
            crossed_ema = any(ema21[k] is not None and candles[k]["c"] < ema21[k]
                              for k in range(i + 1, exit_idx + 1))
        else:
            pk_h = min(win, key=lambda c: c["l"])
            pk_c = min(win, key=lambda c: c["c"])
            peak_R = (entry - pk_h["l"]) / risk
            peak_close_R = (entry - pk_c["c"]) / risk
            pr = pk_h["h"] - pk_h["l"]
            wick = (pk_h["c"] - pk_h["l"]) / pr if pr > 0 else 0
            crossed_ema = any(ema21[k] is not None and candles[k]["c"] > ema21[k]
                              for k in range(i + 1, exit_idx + 1))
        pk_i = ts_to_idx[pk_h["ts"]]
        tr.update({
            "peak_R": round(peak_R, 2), "peak_close_R": round(peak_close_R, 2),
            "peak_pct": round((peak_R * risk / entry * 100), 3),
            "candles_to_peak": pk_i - i,
            "peak_wick_frac": round(wick, 2),
            "crossed_ema21_before_exit": crossed_ema,
            "risk_pct": round(risk / entry * 100, 4),
            "candles_held": exit_idx - i,
        })
        # BTC context: return BTC close entry_ts -> exit_ts
        b0 = btc_close_by_ts.get(tr["entry_ts"])
        b1 = btc_close_by_ts.get(tr["exit_ts"])
        tr["btc_ret_pct"] = (round((b1 - b0) / b0 * 100, 3)
                             if b0 is not None and b1 is not None else None)
        trades.append(tr)
    return trades


def peaks_from_saved(trades_json, candles, ema21, btc_close_by_ts, symbol):
    """Peak analysis for SL trades from a saved (screened) trade list."""
    ts_to_idx = {c["ts"]: i for i, c in enumerate(candles)}
    out = []
    for t in trades_json:
        if t["symbol"] != symbol or t["reason"] != "sl":
            continue
        i, j = ts_to_idx[t["entry_ts"]], ts_to_idx[t["exit_ts"]]
        entry, sl, risk = t["entry"], t["sl"], t["risk"]
        direction = t["direction"]
        win = candles[i + 1:j + 1]
        if not win:
            continue
        if direction == "long":
            pk_h = max(win, key=lambda c: c["h"])
            pk_c = max(win, key=lambda c: c["c"])
            peak_R = (pk_h["h"] - entry) / risk
            peak_close_R = (pk_c["c"] - entry) / risk
            pr = pk_h["h"] - pk_h["l"]
            wick = (pk_h["h"] - pk_h["c"]) / pr if pr > 0 else 0
            crossed = any(ema21[k] is not None and candles[k]["c"] < ema21[k]
                          for k in range(i + 1, j + 1))
        else:
            pk_h = min(win, key=lambda c: c["l"])
            pk_c = min(win, key=lambda c: c["c"])
            peak_R = (entry - pk_h["l"]) / risk
            peak_close_R = (entry - pk_c["c"]) / risk
            pr = pk_h["h"] - pk_h["l"]
            wick = (pk_h["c"] - pk_h["l"]) / pr if pr > 0 else 0
            crossed = any(ema21[k] is not None and candles[k]["c"] > ema21[k]
                          for k in range(i + 1, j + 1))
        b0 = btc_close_by_ts.get(t["entry_ts"])
        b1 = btc_close_by_ts.get(t["exit_ts"])
        out.append({
            "symbol": symbol, "direction": direction,
            "entry_ts": t["entry_ts"], "entry": entry, "sl": sl, "risk": risk,
            "exit_ts": t["exit_ts"], "outcome_R": t["outcome_R"],
            "peak_R": round(peak_R, 2), "peak_close_R": round(peak_close_R, 2),
            "peak_pct": round(peak_R * risk / entry * 100, 3),
            "candles_to_peak": ts_to_idx[pk_h["ts"]] - i,
            "peak_wick_frac": round(wick, 2),
            "crossed_ema21_before_exit": crossed,
            "risk_pct": round(risk / entry * 100, 4),
            "candles_held": j - i,
            "btc_ret_pct": (round((b1 - b0) / b0 * 100, 3)
                            if b0 is not None and b1 is not None else None),
        })
    return out


def classify(tr):
    """2-3 kondisi pembalikan: A tak sempat naik; B naik lalu berbalik,
    dipisah ikut-BTC vs idiosinkratik."""
    if tr["peak_R"] < 0.5:
        return "A_tak_sempat_naik"
    btc = tr["btc_ret_pct"]
    adverse = (btc is not None and
               ((tr["direction"] == "long" and btc <= -0.5) or
                (tr["direction"] == "short" and btc >= 0.5)))
    return "B1_naik_lalu_ikut_BTC" if adverse else "B2_naik_lalu_idiosinkratik"


def aggregate(sl_trades):
    n = len(sl_trades)
    if n == 0:
        return {"n_sl": 0}
    groups = {}
    for t in sl_trades:
        groups[classify(t)] = groups.get(classify(t), 0) + 1
    return {
        "n_sl": n,
        "median_peak_R": round(statistics.median(t["peak_R"] for t in sl_trades), 2),
        "mean_peak_R": round(statistics.mean(t["peak_R"] for t in sl_trades), 2),
        "median_peak_close_R": round(statistics.median(t["peak_close_R"] for t in sl_trades), 2),
        "median_peak_pct": round(statistics.median(t["peak_pct"] for t in sl_trades), 3),
        "pct_peak_ge_0.5R": round(100 * sum(1 for t in sl_trades if t["peak_R"] >= 0.5) / n, 1),
        "pct_peak_ge_1R": round(100 * sum(1 for t in sl_trades if t["peak_R"] >= 1.0) / n, 1),
        "pct_peak_close_ge_1R": round(100 * sum(1 for t in sl_trades if t["peak_close_R"] >= 1.0) / n, 1),
        "groups_pct": {k: round(100 * v / n, 1) for k, v in sorted(groups.items())},
        "median_risk_pct": round(statistics.median(t["risk_pct"] for t in sl_trades), 3),
        "median_candles_to_peak": statistics.median(t["candles_to_peak"] for t in sl_trades),
        "median_candles_held": statistics.median(t["candles_held"] for t in sl_trades),
        "pct_peak_wick_rejection": round(100 * sum(1 for t in sl_trades if t["peak_wick_frac"] >= 0.4) / n, 1),
        "pct_crossed_ema21_before_exit": round(100 * sum(1 for t in sl_trades if t["crossed_ema21_before_exit"]) / n, 1),
        "median_btc_ret_pct": (round(statistics.median(t["btc_ret_pct"] for t in sl_trades if t["btc_ret_pct"] is not None), 3)
                               if any(t["btc_ret_pct"] is not None for t in sl_trades) else None),
    }


def main():
    print("[B] loading klines...")
    data = {}
    for sym in COINS:
        data[sym] = B.load_symbol(sym)
        print(f"  {sym}: {len(data[sym])} candles")
    btc_close = {c["ts"]: c["c"] for c in data["BTC"]}

    print("[B] unscreened replay, kedua varian...")
    replay = {}  # (sym, variant) -> sl trades
    for sym in COINS:
        candles = data[sym]
        closes = [c["c"] for c in candles]
        ema21 = R.ema(closes)
        atr14 = R.atr(candles)
        h1 = R.resample_1h(candles)
        h1_ema50 = R.ema([c["c"] for c in h1], 50)
        map1h = mtf_index_map(candles, h1, 3600000)
        evs = []
        for i in range(21, len(candles)):
            for direction in ("long", "short"):
                ev = R.evaluate(candles, i, direction, ema21, atr14,
                                vol_mode="mult", avoid_on=True)
                if not ev["passed"]:
                    continue
                lv = R.compute_levels(candles, i, direction, ema21)
                mtf_ok = None
                hi = map1h[i]
                if hi >= 0 and h1_ema50[hi] is not None:
                    mtf_ok = (h1[hi]["c"] > h1_ema50[hi] if direction == "long"
                              else h1[hi]["c"] < h1_ema50[hi])
                evs.append({"symbol": sym, "i": i, "direction": direction,
                            "entry": lv["entry"], "sl": lv["sl"],
                            "tp1": lv["tp1"], "risk": lv["risk"],
                            "mtf_ok": mtf_ok})
        tr1 = simulate_with_peaks(evs, candles, ema21, btc_close)
        tr2 = simulate_with_peaks([e for e in evs if e["mtf_ok"] is True],
                                  candles, ema21, btc_close)
        replay[(sym, "#1")] = [t for t in tr1 if t["reason"] == "sl"]
        replay[(sym, "#2")] = [t for t in tr2 if t["reason"] == "sl"]
        print(f"  {sym}: unscreened #1 {len(tr1)} trades ({len(replay[(sym,'#1')])} SL) | "
              f"#2 {len(tr2)} trades ({len(replay[(sym,'#2')])} SL)")

    print("[B] screened (tersimpan) untuk BTC/ETH/LINK...")
    screened = {}
    s1 = json.load(open(os.path.join(WORKDIR, "backtest_screened_avoid_on.json")))
    s2 = json.load(open(os.path.join(WORKDIR, "..", "mk-method-mtf",
                                     "backtest_mtf-1h-ema50.json")))
    for sym in ["BTC", "ETH", "LINK"]:
        candles = data[sym]
        ema21 = R.ema([c["c"] for c in candles])
        screened[(sym, "#1")] = peaks_from_saved(s1["trades"], candles, ema21, btc_close, sym)
        screened[(sym, "#2")] = peaks_from_saved(s2["trades"], candles, ema21, btc_close, sym)
        print(f"  {sym}: screened #1 {len(screened[(sym,'#1')])} SL | "
              f"#2 {len(screened[(sym,'#2')])} SL")

    results = {"window": "2025-01-01..2025-10-31", "tf": "15m",
               "coins": COINS, "unscreened": {}, "screened": {}}
    for (sym, var), tr in replay.items():
        results["unscreened"][f"{sym} {var}"] = aggregate(tr)
    for (sym, var), tr in screened.items():
        results["screened"][f"{sym} {var}"] = aggregate(tr)

    # simpan trade-level SL (unscreened) untuk audit
    with open(os.path.join(WORKDIR, "sl_reversal_trades.json"), "w") as f:
        json.dump({f"{s} {v}": replay[(s, v)] for (s, v) in replay}, f)
    with open(os.path.join(WORKDIR, "sl_reversal_results.json"), "w") as f:
        json.dump(results, f, indent=1)

    print("\n===== UNSCREENED (replay, 6 koin) =====")
    for k in sorted(results["unscreened"]):
        print(f"{k}: {json.dumps(results['unscreened'][k])}")
    print("\n===== SCREENED (tersimpan, BTC/ETH/LINK) =====")
    for k in sorted(results["screened"]):
        print(f"{k}: {json.dumps(results['screened'][k])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
