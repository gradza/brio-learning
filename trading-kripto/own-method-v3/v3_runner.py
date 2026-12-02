#!/usr/bin/env python3
"""Own-method v3 backtest runner (RESEARCH ONLY — no live scanner, no
forward test, no Space registration).

v3 design (pre-declared 27 Nov 2026, before seeing any v3 numbers):
  Base = v1.1 (score >=4, TP1 1.5R, SL zone - 0.25xATR 1H, leg >= 3xATR H4,
  CHoCH + reversal + volume 1.5x on 15M, TP split 50% / TP2 Fib 161.8%,
  timeout 7d, kill-switch -2R/day, max 4 parallel).
  Change 1 (main): EMA21-15M invalidation exit — exit the full (remaining)
    position at market when a 15M candle closes back through EMA21(15M)
    against the trade. Evidence: SL-reversal analysis 24 Nov 2026 (~50%
    of SL trades had a close back through EMA21 before the SL was hit;
    median SL-trade life 2-3 candles) + v1.1 trade anatomy (OOS: 17x -1R
    full SL vs only 4 big TP2 winners; 8 of 13 TP1 hits returned to BE).
  Change 2: LEG_MIN_ATR 3.0 -> 2.0 (more zones; diagnostic 27 Nov 2026:
    48/100 symbols had no valid zone because leg < 3xATR).
  Variants:
    v3sanity: flags OFF, v1.1 params — MUST reproduce v1.1 exactly
      (IS +0.219R/PF 1.415/n=38, OOS -0.001R/PF 0.999/n=31). Abort if not.
    v3a: early-exit ONLY (leg 3.0) — isolates the new rule.
    v3:  early-exit + leg 2.0 — the v3 candidate.
    v3c: v3 + FULL_EXIT_TP1 (whole position out at TP1, no split/TP2) —
      tests whether the split structure earns its keep.

Target (pre-declared): OOS avg R >= +0.10R AND OOS PF >= 1.2 AND OOS
n >= 30 AND fee-adjusted OOS 0.04% > 0, with IS avg R > 0 (direction
consistent). Supporting: OOS t-stat (mean / (sd/sqrt(n))) reported.
Selection uses OOS -> winner numbers are optimistic (data-snooping
caveat); forward test remains the true validation.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, "engine_v3")
sys.path.insert(0, ENGINE)
import own_rules as R
import backtest as B

OUTDIR = HERE
os.makedirs(OUTDIR, exist_ok=True)

V11 = {"sl": 0.25, "score": 4, "tp1": 1.5, "leg": 3.0, "vol": 1.5}
EXPECTED_V11 = {"IS": {"avg_R": 0.219, "trades": 38},
                "OOS": {"avg_R": -0.001, "trades": 31}}


def t_stat(trades):
    if len(trades) < 2:
        return None
    xs = [t["outcome_R"] for t in trades]
    m = sum(xs) / len(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
    if sd == 0:
        return None
    return round(m / (sd / math.sqrt(len(xs))), 2)


def run(tag, params, early_exit, full_exit_tp1):
    outdir = os.path.join(OUTDIR, tag)
    os.makedirs(outdir, exist_ok=True)
    R.SL_ATR_BUFFER = params["sl"]
    R.SCORE_MIN = params["score"]
    R.TP1_R = params["tp1"]
    R.LEG_MIN_ATR = params["leg"]
    R.VOL_MULT = params["vol"]
    B.EARLY_EXIT_EMA21 = early_exit
    B.FULL_EXIT_TP1 = full_exit_tp1
    B.METHOD_LABEL = f"own-method v3 [{tag}]"
    B.WORKDIR = outdir
    print(f"\n===== V3 {tag} (sl {params['sl']}, score>={params['score']}, "
          f"TP1 {params['tp1']}R, leg {params['leg']}xATR, vol {params['vol']}x, "
          f"early_exit={early_exit}, full_exit_tp1={full_exit_tp1}) =====",
          flush=True)
    B.main()
    res = json.load(open(os.path.join(outdir, "backtest_results.json")))
    trades = res["trades"]
    is_tr = [t for t in trades if t["period"] == "IS"]
    oos_tr = [t for t in trades if t["period"] == "OOS"]
    summary = {
        "tag": tag,
        "params": params,
        "early_exit_ema21": early_exit,
        "full_exit_tp1": full_exit_tp1,
        "metrics_all": res["metrics_all"],
        "metrics_IS_2024": res["metrics_IS_2024"],
        "metrics_OOS_2025": res["metrics_OOS_2025"],
        "fee_adjusted_OOS": res["fee_adjusted_OOS"],
        "exit_reasons_OOS": res["exit_reasons_OOS"],
        "exit_reasons_IS": res["exit_reasons_IS"],
        "t_stat_IS": t_stat(is_tr),
        "t_stat_OOS": t_stat(oos_tr),
        "diagnostics": res["diagnostics"],
    }
    m, o = res["metrics_all"], res["metrics_OOS_2025"]
    print(f"[{tag}] ALL avgR={m['avg_R']:+.3f} PF={m['profit_factor']} "
          f"n={m['trades']} | OOS avgR={o['avg_R']:+.3f} PF={o['profit_factor']} "
          f"n={o['trades']} WR={o['win_rate']}% t={summary['t_stat_OOS']}",
          flush=True)
    return summary


def main():
    summary = {}
    # 1. sanity: flags OFF must reproduce v1.1 exactly
    s0 = run("v3sanity", dict(V11), early_exit=False, full_exit_tp1=False)
    summary["v3sanity"] = s0
    ok = (abs(s0["metrics_IS_2024"]["avg_R"] - EXPECTED_V11["IS"]["avg_R"]) < 1e-9
          and s0["metrics_IS_2024"]["trades"] == EXPECTED_V11["IS"]["trades"]
          and abs(s0["metrics_OOS_2025"]["avg_R"] - EXPECTED_V11["OOS"]["avg_R"]) < 1e-9
          and s0["metrics_OOS_2025"]["trades"] == EXPECTED_V11["OOS"]["trades"])
    summary["_sanity"] = {"v3_engine_flags_off_reproduces_v1.1": ok,
                         "expected": EXPECTED_V11,
                         "got_IS": s0["metrics_IS_2024"],
                         "got_OOS": s0["metrics_OOS_2025"]}
    print("SANITY (flags off == v1.1):", ok, flush=True)
    if not ok:
        with open(os.path.join(OUTDIR, "v3_results.json"), "w") as f:
            json.dump(summary, f, indent=1)
        print("SANITY FAILED — aborting v3 runs.", flush=True)
        return 1

    # 2. v3 variants
    summary["v3a"] = run("v3a", dict(V11), early_exit=True, full_exit_tp1=False)
    p3 = dict(V11)
    p3["leg"] = 2.0
    summary["v3"] = run("v3", p3, early_exit=True, full_exit_tp1=False)
    summary["v3c"] = run("v3c", p3, early_exit=True, full_exit_tp1=True)

    def passes(s):
        o = s["metrics_OOS_2025"]
        f04 = s["fee_adjusted_OOS"].get("0.0004", {})
        return (o["avg_R"] is not None and o["avg_R"] >= 0.10
                and o["profit_factor"] is not None and o["profit_factor"] >= 1.2
                and o["trades"] >= 30
                and f04.get("avg_R_adj") is not None and f04["avg_R_adj"] > 0
                and s["metrics_IS_2024"]["avg_R"] is not None
                and s["metrics_IS_2024"]["avg_R"] > 0)

    passing = [t for t in ("v3a", "v3", "v3c") if passes(summary[t])]
    summary["_selection"] = {
        "target": ("OOS avg R >= +0.10 AND OOS PF >= 1.2 AND OOS n >= 30 AND "
                   "fee-adj OOS 0.04% > 0 AND IS avg R > 0"),
        "passing": passing,
        "winner": (max(passing, key=lambda t: summary[t]["metrics_OOS_2025"]["avg_R"])
                   if passing else None),
        "caveat": ("OOS used for selection -> winner OOS numbers optimistic; "
                   "forward test is the true validation."),
    }
    with open(os.path.join(OUTDIR, "v3_results.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print("\n===== V3 SUMMARY =====")
    for tag in ("v3sanity", "v3a", "v3", "v3c"):
        s = summary[tag]
        m, o = s["metrics_all"], s["metrics_OOS_2025"]
        print(f"{tag:10s} ALL avgR {m['avg_R']:+.3f} PF {m['profit_factor']} n {m['trades']:3d} | "
              f"IS avgR {s['metrics_IS_2024']['avg_R']:+.3f} n {s['metrics_IS_2024']['trades']:3d} | "
              f"OOS avgR {o['avg_R']:+.3f} PF {o['profit_factor']} n {o['trades']:3d} "
              f"WR {o['win_rate']}% t {s['t_stat_OOS']} fee04 {s['fee_adjusted_OOS']['0.0004']['avg_R_adj']}")
    print("passing target:", passing)
    print("winner:", summary["_selection"]["winner"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
