#!/usr/bin/env python3
"""Verifikasi hand-check 3 trade CRT OOS acak (seed tetap) terhadap candle
mentah — dimuat ulang dari zip Binance via B.load_series (independen dari
precompute engine). Dicek: C1/C2 (sweep satu sisi >= 0,05 ATR + close di
dalam range), CHoCH + FVG (entry = near edge FVG terbaru yang belum
terisi), candle fill pertama yang menyentuh entry, candle exit (TP/SL/
timeout 48 jam) + aritmetika outcome_R. Semua keputusan hanya memakai
candle yang sudah close (tidak ada lookahead).

Pemakaian: python3 verify_trade.py
"""
import bisect
import json
import os
import random
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE_V3 = os.path.abspath(os.path.join(
    HERE, "..", "..", "own-method-v3", "engine_v3"))
sys.path.insert(0, ENGINE_V3)
sys.path.insert(0, HERE)
import backtest as B
import own_rules as R
import crt_engine as E

MS_15M, MS_4H = 900000, 4 * 3600000


def ts_str(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime(
        "%Y-%m-%d %H:%M UTC")


def check_trade(tr, data):
    sym = tr["symbol"]
    h4, c15 = data[sym]["4h"], data[sym]["15m"]
    c15_ts = [c["ts"] for c in c15]
    atr4 = R.atr(h4, 14)
    j = next(i for i, c in enumerate(h4) if c["ts"] == tr["c1_ts"])
    c1, c2, c3 = h4[j], h4[j + 1], h4[j + 2]
    print(f"\n--- {tr['combo']} {sym} {tr['direction']} "
          f"entry_ts={ts_str(tr['entry_ts'])} reason={tr['reason']} "
          f"outcome={tr['outcome_R']}R ---")
    print(f"C1 {ts_str(c1['ts'])}: O{c1['o']} H{c1['h']} L{c1['l']} C{c1['c']}")
    print(f"C2 {ts_str(c2['ts'])}: O{c2['o']} H{c2['h']} L{c2['l']} C{c2['c']}")
    rng = c1["h"] - c1["l"]
    s_lo = c1["l"] - c2["l"]
    s_hi = c2["h"] - c1["h"]
    a = atr4[j + 1]
    print(f"range={rng:.6g} sweep_lo={s_lo:.6g} sweep_hi={s_hi:.6g} "
          f"ATR14={a:.6g} min_sweep={0.05*a:.6g} "
          f"close_inside={c2['c'] < c1['h'] and c2['c'] > c1['l']}")
    assert (s_lo > 0) != (s_hi > 0), "harus tepat satu sisi tersapu"
    assert c2["c"] < c1["h"] and c2["c"] > c1["l"], "C2 harus close di dalam"
    depth = s_lo if s_lo > 0 else s_hi
    assert depth >= 0.05 * a, "sweep terlalu dangkal"
    assert abs(depth / rng * 100 - tr["sweep_depth_pct_range"]) < 0.01
    wick = c2["l"] if tr["direction"] == "long" else c2["h"]
    sl_exp = wick * (1 - 0.0025) if tr["direction"] == "long" \
        else wick * (1 + 0.0025)
    print(f"SL tercatat={tr['sl']:.6g} SL hitung-ulang={sl_exp:.6g}")
    assert abs(sl_exp - tr["sl"]) < 1e-9
    eq = (c1["h"] + c1["l"]) / 2
    tp_exp = (c1["h"] if tr["direction"] == "long" else c1["l"])
    print(f"TP tercatat={tr['tp']:.6g} TP hitung-ulang={tp_exp:.6g} EQ={eq:.6g}")
    assert abs(tp_exp - tr["tp"]) < 1e-9

    # --- cari ulang CHoCH + FVG di C3 (logika sama, ditulis ulang di sini)
    k0 = bisect.bisect_left(c15_ts, c3["ts"])
    k1 = bisect.bisect_left(c15_ts, c3["ts"] + MS_4H) - 1
    sw = R.swing_fractals(c15)
    hi_p, hi_i, lo_p, lo_i = E._last_swing_arrays(c15, sw)
    fvg_by_form = {f["i"]: f for f in R.find_fvgs(c15)}
    c2_first = bisect.bisect_left(c15_ts, c2["ts"])
    want = "bull" if tr["direction"] == "long" else "bear"
    choch_k = None
    pending_k = None
    entry_found = None
    for k in range(k0, k1 + 1):
        if choch_k is None:
            if tr["direction"] == "long":
                if (hi_i[k] is not None and hi_i[k] >= c2_first
                        and c15[k]["c"] > hi_p[k]):
                    choch_k = k
            else:
                if (lo_i[k] is not None and lo_i[k] >= c2_first
                        and c15[k]["c"] < lo_p[k]):
                    choch_k = k
        if choch_k is not None:
            for fi in range(k, k0 - 1, -1):
                cand = fvg_by_form.get(fi)
                if cand is None or cand["kind"] != want:
                    continue
                if not R.fvg_unfilled(cand, c15, k):
                    continue
                entry_found = cand["hi"] if tr["direction"] == "long" \
                    else cand["lo"]
                pending_k = k
                break
            if entry_found is not None:
                break
    assert entry_found is not None, "FVG+CHoCH tidak ketemu ulang"
    print(f"CHoCH candle idx={choch_k} {ts_str(c15[choch_k]['ts'])} "
          f"close={c15[choch_k]['c']}")
    print(f"pending dibuat di candle idx={pending_k} "
          f"{ts_str(c15[pending_k]['ts'])} entry hitung-ulang={entry_found:.6g} "
          f"entry tercatat={tr['entry']:.6g}")
    assert abs(entry_found - tr["entry"]) < 1e-9

    # --- fill: candle pertama setelah pending yang menyentuh entry
    fill_m = None
    for m in range(pending_k + 1, k1 + 1):
        c = c15[m]
        if ((tr["direction"] == "long" and c["l"] <= tr["entry"])
                or (tr["direction"] == "short" and c["h"] >= tr["entry"])):
            fill_m = m
            break
    assert fill_m is not None, "fill tidak ketemu ulang"
    print(f"fill candle idx={fill_m} {ts_str(c15[fill_m]['ts'])} "
          f"O{c15[fill_m]['o']} H{c15[fill_m]['h']} L{c15[fill_m]['l']} "
          f"C{c15[fill_m]['c']} -> entry_ts hitung-ulang="
          f"{ts_str(c15[fill_m]['ts'] + MS_15M)}")
    assert c15[fill_m]["ts"] + MS_15M == tr["entry_ts"]

    # --- exit: sejak candle fill, TP/SL dulu (SL menang seri), lalu timeout
    risk = abs(tr["entry"] - tr["sl"])
    exit_m = None
    for m in range(fill_m, len(c15)):
        c = c15[m]
        hit_sl = (c["l"] <= tr["sl"] if tr["direction"] == "long"
                  else c["h"] >= tr["sl"])
        hit_tp = (c["h"] >= tr["tp"] if tr["direction"] == "long"
                  else c["l"] <= tr["tp"])
        close_ts = c["ts"] + MS_15M
        if hit_sl or hit_tp or close_ts >= tr["entry_ts"] + 48 * 3600000:
            exit_m = m
            break
    assert exit_m is not None
    c = c15[exit_m]
    print(f"exit candle idx={exit_m} {ts_str(c['ts'])} "
          f"O{c['o']} H{c['h']} L{c['l']} C{c['c']} "
          f"-> exit_ts hitung-ulang={ts_str(c['ts'] + MS_15M)} "
          f"tercatat={ts_str(tr['exit_ts'])}")
    assert c["ts"] + MS_15M == tr["exit_ts"]
    hit_sl = (c["l"] <= tr["sl"] if tr["direction"] == "long"
              else c["h"] >= tr["sl"])
    hit_tp = (c["h"] >= tr["tp"] if tr["direction"] == "long"
              else c["l"] <= tr["tp"])
    if hit_sl:
        reason, outcome = "sl", -1.0
        assert tr["exit_price"] == tr["sl"]
    elif hit_tp:
        # outcome dari harga (bukan tp_r yang dibulatkan 3 desimal di record)
        reason = "tp"
        outcome = ((tr["tp"] - tr["entry"]) / risk if tr["direction"] == "long"
                   else (tr["entry"] - tr["tp"]) / risk)
        assert tr["exit_price"] == tr["tp"]
    else:
        reason = "timeout_48h"
        outcome = ((c["c"] - tr["entry"]) / risk if tr["direction"] == "long"
                   else (tr["entry"] - c["c"]) / risk)
        assert tr["exit_price"] == c["c"]
    print(f"reason hitung-ulang={reason} tercatat={tr['reason']} | "
          f"outcome hitung-ulang={round(outcome, 4)} tercatat={tr['outcome_R']}")
    assert reason == tr["reason"]
    assert abs(round(outcome, 4) - tr["outcome_R"]) < 1e-9
    print("OK — semua cocok dengan candle mentah, tanpa lookahead.")


def main():
    res = json.load(open(os.path.join(HERE, "crt_results.json")))
    oos = [t for t in res["CRT-1"]["trades"] if t["period"] == "OOS"]
    rng = random.Random(29)
    picks = []
    for reason in ("tp", "sl", "timeout_48h"):
        pool = [t for t in oos if t["reason"] == reason]
        picks.append(rng.choice(pool))
    print(f"[verify] memuat klines mentah untuk "
          f"{sorted({t['symbol'] for t in picks})} ...", flush=True)
    data = {}
    for sym in sorted({t["symbol"] for t in picks}):
        data[sym] = {}
        for iv in ("4h", "15m"):
            data[sym][iv], miss = B.load_series(sym, iv)
            assert not miss, miss
        print(f"  {sym}: 4h={len(data[sym]['4h'])} "
              f"15m={len(data[sym]['15m'])}", flush=True)
    for tr in picks:
        check_trade(tr, data)
    print("\n[verify] 3/3 trade OOS terverifikasi cocok dengan candle mentah.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
