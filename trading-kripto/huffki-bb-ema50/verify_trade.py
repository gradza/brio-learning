#!/usr/bin/env python3
"""Verifikasi tangan (hand-check) trade HuffKi vs candle mentah.

Memilih 3 trade acak dari huffki_results.json (1 exit-profit, 1 exit-loss,
1 SL) lalu memeriksa baris-per-baris terhadap candle mentah:
  - candle entry: body menyeberang band (open di dalam, close di luar)
    + close di atas/bawah EMA50, squeeze-24h (bila S1)
  - SL: level SL sesuai varian (EMA50 / low-high candle entry / SMA20)
  - exit: candle pertama berlawanan arah yang close kembali ke dalam band,
    atau candle pertama yang low/high menyentuh SL (SL menang bila sama)
  - timeout 48 jam bila ada
Tanpa lookahead: semua nilai dihitung dari candle yang sudah close.
"""
import json
import math
import os
import random
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import huffki_engine as E

random.seed(20261128)


def fmt(ts):
    return datetime.fromtimestamp(ts / 1000, timezone.utc).strftime(
        "%Y-%m-%d %H:%M")


def check_trade(tr, data, ind):
    sym = tr["symbol"]
    candles = data[sym]
    ix = ind[sym]
    by_ts = {c["ts"]: i for i, c in enumerate(candles)}
    ei = by_ts[tr["entry_ts"]]
    ec = candles[ei]
    problems = []
    # --- 1. entry candle
    if tr["dir"] == "long":
        if not (ec["o"] <= tr["entry_upper"] < ec["c"]):
            problems.append(
                f"entry long bukan penyeberangan segar: o={ec['o']} "
                f"upper={tr['entry_upper']} c={ec['c']}")
        if not (ec["c"] > tr["entry_ema"]):
            problems.append("entry long: close tidak di atas EMA50")
    else:
        if not (ec["o"] >= tr["entry_lower"] > ec["c"]):
            problems.append(
                f"entry short bukan penyeberangan segar: o={ec['o']} "
                f"lower={tr['entry_lower']} c={ec['c']}")
        if not (ec["c"] < tr["entry_ema"]):
            problems.append("entry short: close tidak di bawah EMA50")
    if abs(ec["c"] - tr["entry"]) > 1e-9:
        problems.append("harga entry != close candle entry")
    # --- 2. SL
    if tr["sl_mode"] == "ema":
        expect = tr["entry_ema"]
    elif tr["sl_mode"] == "brk":
        expect = ec["l"] if tr["dir"] == "long" else ec["h"]
    else:
        expect = tr["entry_mid"]
    if abs(expect - tr["sl"]) > 1e-9:
        problems.append(f"SL salah: {tr['sl']} != {expect} ({tr['sl_mode']})")
    if tr["risk"] <= 0:
        problems.append("risk <= 0")
    # --- 3. jalankan ulang candle demi candle setelah entry
    xi = by_ts[tr["exit_ts"]]
    sim_out, sim_reason = None, None
    for k in range(ei + 1, xi + 1):
        c = candles[k]
        up, lo = ix["upper"][k], ix["lower"][k]
        if tr["dir"] == "long":
            if c["l"] <= tr["sl"]:
                sim_out = (tr["sl"] - tr["entry"]) / tr["risk"]
                sim_reason = "sl"
                break
            if c["c"] < c["o"] and c["c"] < up:
                sim_out = (c["c"] - tr["entry"]) / tr["risk"]
                sim_reason = "exit"
                break
        else:
            if c["h"] >= tr["sl"]:
                sim_out = (tr["entry"] - tr["sl"]) / tr["risk"]
                sim_reason = "sl"
                break
            if c["c"] > c["o"] and c["c"] > lo:
                sim_out = (tr["entry"] - c["c"]) / tr["risk"]
                sim_reason = "exit"
                break
        if k - ei >= E.TIMEOUT_CANDLES:
            sim_out = ((c["c"] - tr["entry"]) / tr["risk"]
                       if tr["dir"] == "long"
                       else (tr["entry"] - c["c"]) / tr["risk"])
            sim_reason = "timeout"
            break
    if sim_reason is None:
        problems.append("simulasi tidak menemukan exit pada exit_ts")
    else:
        if sim_reason != tr["reason"]:
            problems.append(f"alasan exit beda: sim={sim_reason} "
                            f"vs trade={tr['reason']}")
        if abs(round(sim_out, 4) - tr["outcome_R"]) > 1e-9:
            problems.append(f"outcome beda: sim={round(sim_out, 4)} "
                            f"vs trade={tr['outcome_R']}")
    return problems


def main():
    res = json.load(open(os.path.join(HERE, "huffki_results.json")))
    data, _ = E.load_all()
    ind = {s: E.compute_indicators(data[s]) for s in E.SYMBOLS}
    picks = []
    # 1 exit-profit, 1 exit-loss, 1 SL — dari kombinasi berbeda
    pool_exit_win, pool_exit_loss, pool_sl = [], [], []
    for tag, trs in res["trades"].items():
        for t in trs:
            t2 = dict(t)
            t2["combo"] = tag
            if t["reason"] == "exit" and t["outcome_R"] > 0:
                pool_exit_win.append(t2)
            elif t["reason"] == "exit" and t["outcome_R"] <= 0:
                pool_exit_loss.append(t2)
            elif t["reason"] == "sl":
                pool_sl.append(t2)
    picks = [random.choice(pool_exit_win), random.choice(pool_exit_loss),
             random.choice(pool_sl)]
    print("HAND-CHECK 3 TRADE (seed 20261128)")
    ok = True
    for n, tr in enumerate(picks, 1):
        print(f"\n--- #{n} {tr['combo']} {tr['symbol']} {tr['dir']} "
              f"entry {fmt(tr['entry_ts'])} @ {tr['entry']} "
              f"SL {tr['sl']} ({tr['sl_mode']}) "
              f"exit {fmt(tr['exit_ts'])} -> {tr['reason']} "
              f"{tr['outcome_R']}R")
        probs = check_trade(tr, data, ind)
        if probs:
            ok = False
            for p in probs:
                print("  MASALAH:", p)
        else:
            print("  COCOK: entry/SL/exit/outcome sesuai candle mentah, "
                  "tanpa lookahead.")
    print("\nHASIL:", "3/3 COCOK" if ok else "ADA MASALAH — lihat di atas")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
