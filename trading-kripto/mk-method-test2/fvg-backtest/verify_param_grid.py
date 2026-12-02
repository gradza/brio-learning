#!/usr/bin/env python3
"""Verifikasi independen param_grid_results.json + cek robustness.

1. Hitung ulang dari daftar trade mentah (tanpa memakai ringkasan):
   n, avg R, PF, WR, fee-adj 0,04% (fee_R = 0,0004 / (|entry-sl|/entry)),
   t-stat, MDD kronologis — bandingkan dengan metrics di ringkasan.
2. Robustness OOS untuk kandidat utama: ex-top-10 avg R, sebaran per
   simbol, t-stat IS, dan perbandingan berpasangan vs baseline (trade
   yang sama vs trade baru).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FN = os.path.join(HERE, "param_grid_results.json")

FOCUS = ["B5d-base", "B5d-ote079", "B5d-buf0", "B5d-ote079-buf0",
         "B5d-buf0-floor2", "N5b-base", "N5b-tp4"]


def stats(trades):
    n = len(trades)
    if n == 0:
        return None
    xs = [t["outcome_R"] for t in trades]
    tot = sum(xs)
    avg = tot / n
    wins = [x for x in xs if x > 0]
    losses = [-x for x in xs if x < 0]
    pf = (sum(wins) / sum(losses)) if losses else float("inf")
    wr = 100.0 * len(wins) / n
    m = avg
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else 0
    t = m / (sd / math.sqrt(n)) if sd else None
    # fee-adj: fee 0,04% sekali per trade, fee_R = 0,0004 / risk_pct
    fee_adj = []
    for tr in trades:
        rp = abs(tr["entry"] - tr["sl"]) / tr["entry"]
        fee_adj.append(tr["outcome_R"] - 0.0004 / rp if rp > 0 else tr["outcome_R"])
    fee_avg = sum(fee_adj) / n
    # MDD kronologis by exit_ts
    eq, peak, mdd = 0.0, 0.0, 0.0
    for tr in sorted(trades, key=lambda x: x["exit_ts"]):
        eq += tr["outcome_R"]
        peak = max(peak, eq)
        mdd = max(mdd, peak - eq)
    return {"n": n, "avg_R": round(avg, 4), "PF": round(pf, 3),
            "WR": round(wr, 2), "t": round(t, 2) if t is not None else None,
            "fee_adj": round(fee_avg, 4), "MDD": round(mdd, 2),
            "total_R": round(tot, 2)}


def main():
    with open(FN) as f:
        data = json.load(f)
    res = data["results"]
    print("=== 1. VERIFIKASI headline (hitung ulang dari trade mentah) ===")
    bad = 0
    for key, s in res.items():
        for per in ("IS", "OOS"):
            tr = [t for t in s["trades"] if t["period"] == per]
            mine = stats(tr)
            m = s[f"metrics_{per}_2024" if per == "IS" else "metrics_OOS_2025"]
            fa = s[f"fee_adjusted_{per}_0.04pct"]["avg_R_adj"]
            ok = (mine["n"] == m["trades"]
                  and abs(mine["avg_R"] - m["avg_R"]) < 0.005
                  and abs(mine["PF"] - (m["profit_factor"] or 0)) < 0.005
                  and abs(mine["WR"] - m["win_rate"]) < 0.05
                  and abs(mine["fee_adj"] - fa) < 0.005
                  and abs(mine["MDD"] - m["max_drawdown_R"]) < 0.05)
            if not ok:
                bad += 1
                print(f"  TIDAK COCOK {key} {per}: saya={mine} ringkasan="
                      f"n={m['trades']} avg={m['avg_R']} PF={m['profit_factor']} "
                      f"WR={m['win_rate']} fee={fa} MDD={m['max_drawdown_R']}")
    print(f"  {'SEMUA COCOK' if bad == 0 else f'{bad} KETIDAKCOCOKAN'} "
          f"({len(res)} kombinasi x IS/OOS)", flush=True)

    print("\n=== 2. ROBUSTNESS OOS (kandidat utama) ===")
    for key in FOCUS:
        s = res[key]
        oos = [t for t in s["trades"] if t["period"] == "OOS"]
        iss = [t for t in s["trades"] if t["period"] == "IS"]
        st_o = stats(oos)
        st_i = stats(iss)
        top10 = sorted(oos, key=lambda t: t["outcome_R"], reverse=True)[:10]
        rest = sorted(oos, key=lambda t: t["outcome_R"], reverse=True)[10:]
        ex10 = sum(t["outcome_R"] for t in rest) / len(rest) if rest else None
        top10_share = sum(t["outcome_R"] for t in top10) / st_o["total_R"] \
            if st_o["total_R"] else None
        per_sym = {}
        for t in oos:
            per_sym[t["symbol"]] = per_sym.get(t["symbol"], 0) + t["outcome_R"]
        pos_sym = sum(1 for v in per_sym.values() if v > 0)
        print(f"{key}: OOS avgR={st_o['avg_R']} PF={st_o['PF']} n={st_o['n']} "
              f"t={st_o['t']} fee04={st_o['fee_adj']} | IS t={st_i['t']} "
              f"avgR={st_i['avg_R']} | ex-top10 avgR={ex10:.3f} "
              f"(top10 = {top10_share:.0%} dari total) | simbol positif "
              f"{pos_sym}/15 | MDD OOS={st_o['MDD']}R")

    print("\n=== 3. PERBANDINGAN BERPASANGAN vs BASELINE (OOS) ===")
    base = { (t["symbol"], t["entry_ts"]): t["outcome_R"]
             for t in res["B5d-base"]["trades"] if t["period"] == "OOS" }
    for key in ("B5d-ote079", "B5d-buf0", "B5d-ote079-buf0"):
        tr = [t for t in res[key]["trades"] if t["period"] == "OOS"]
        same = [t for t in tr if (t["symbol"], t["entry_ts"]) in base]
        new = [t for t in tr if (t["symbol"], t["entry_ts"]) not in base]
        base_same = sum(base[(t["symbol"], t["entry_ts"])] for t in same)
        print(f"{key} vs base: trade sama={len(same)} (R kandidat "
              f"{sum(t['outcome_R'] for t in same):+.1f} vs R base "
              f"{base_same:+.1f}), trade baru={len(new)} "
              f"(R {sum(t['outcome_R'] for t in new):+.1f}, "
              f"avg {sum(t['outcome_R'] for t in new)/len(new):+.3f}) "
              f"| trade base yang hilang: "
              f"{len(base) - len(same)}")

    print("\n=== 4. SEBARAN PER SIMBOL OOS — B5d-ote079-buf0 ===")
    tr = [t for t in res["B5d-ote079-buf0"]["trades"] if t["period"] == "OOS"]
    per_sym = {}
    for t in tr:
        d = per_sym.setdefault(t["symbol"], [0, 0])
        d[0] += 1
        d[1] += t["outcome_R"]
    for sym, (n, tot) in sorted(per_sym.items(), key=lambda kv: -kv[1][1]):
        print(f"  {sym:5s} n={n:3d} total={tot:+8.2f}R avg={tot/n:+.3f}R")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
