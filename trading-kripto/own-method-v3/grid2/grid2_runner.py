#!/usr/bin/env python3
"""Grid 2 for own-method v1.1 (pre-declared, 9 combos) — backtest ONLY.

Basis v1.1: SL_ATR_BUFFER=0.25, SCORE_MIN=4, TP1_R=1.5, LEG_MIN_ATR=3.0,
VOL_MULT=1.5, ZONE_TTL 96h, timeout 7 days, kill-switch -2R/day, max 4 parallel.

Combos (fixed BEFORE seeing results — do not add combos after seeing results):
  G0 baseline v1.1 (reproduction gate — must match grid_results.json
     sl0.25_score4_tp1.5: IS +0.219R/PF 1.415/n=38, OOS -0.001R/PF 0.999/n=31;
     if mismatch, STOP and report, do not continue)
  G1 LEG_MIN_ATR=2.0
  G2 LEG_MIN_ATR=2.0 + SCORE_MIN=3
  G3 TP1_R=1.0
  G4 SL_ATR_BUFFER=0.5 + LEG_MIN_ATR=2.0
  G5 SL_ATR_BUFFER=0.5 + SCORE_MIN=3 + TP1_R=1.0 + LEG_MIN_ATR=2.0
  G6 VOL_MULT=1.0 (no volume gate)
  G7 timeout 3 days (B.TIMEOUT_MS = 3*24*3600*1000)
  G8 LEG_MIN_ATR=2.0 + TP1_R=2.0

Selection criterion (pre-declared, before seeing results):
  OOS avg R > 0 AND OOS PF > 1 AND OOS trades >= 30
  AND fee-adjusted OOS at 0.04% round-trip > 0.
  IS reported for consistency only, not for selection.

CAVEAT (data-snooping): OOS 2025 is used here for SELECTION, so any
winning combo's OOS numbers are optimistic. Forward test is the true
out-of-sample validation. If no combo passes, v1.1 stays NOT VIABLE.

Read-only wrt live dirs: this runner only writes under grid2/ and imports
the engine copy in own-method-v3/engine/ (data/ is a symlink, never copied).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(os.path.dirname(HERE), "engine")
sys.path.insert(0, ENGINE)
import own_rules as R
import backtest as B

GRID_DIR = HERE
os.makedirs(GRID_DIR, exist_ok=True)

DAY_MS = 24 * 3600 * 1000
BASE = dict(sl_atr_buffer=0.25, score_min=4, tp1_r=1.5,
            leg_min_atr=3.0, vol_mult=1.5, timeout_days=7)

COMBOS = [
    ("G0_baseline_v1.1", {}),
    ("G1_leg2.0", {"leg_min_atr": 2.0}),
    ("G2_leg2.0_score3", {"leg_min_atr": 2.0, "score_min": 3}),
    ("G3_tp1_1.0", {"tp1_r": 1.0}),
    ("G4_sl0.5_leg2.0", {"sl_atr_buffer": 0.5, "leg_min_atr": 2.0}),
    ("G5_sl0.5_score3_tp1_1.0_leg2.0",
     {"sl_atr_buffer": 0.5, "score_min": 3, "tp1_r": 1.0, "leg_min_atr": 2.0}),
    ("G6_vol1.0", {"vol_mult": 1.0}),
    ("G7_timeout3d", {"timeout_days": 3}),
    ("G8_leg2.0_tp1_2.0", {"leg_min_atr": 2.0, "tp1_r": 2.0}),
]

# Reference values G0 must reproduce (grid/grid_results.json, corrected version)
REF_G0 = {
    "metrics_IS_2024": {"avg_R": 0.219, "profit_factor": 1.415, "trades": 38},
    "metrics_OOS_2025": {"avg_R": -0.001, "profit_factor": 0.999, "trades": 31},
}


def main():
    summary = {}
    for tag, over in COMBOS:
        p = {**BASE, **over}
        outdir = os.path.join(GRID_DIR, tag)
        os.makedirs(outdir, exist_ok=True)
        R.SL_ATR_BUFFER = p["sl_atr_buffer"]
        R.SCORE_MIN = p["score_min"]
        R.TP1_R = p["tp1_r"]
        R.LEG_MIN_ATR = p["leg_min_atr"]
        R.VOL_MULT = p["vol_mult"]
        B.TIMEOUT_MS = p["timeout_days"] * DAY_MS
        B.WORKDIR = outdir
        print(f"\n===== GRID2 {tag} {p} =====", flush=True)
        B.main()
        res = json.load(open(os.path.join(outdir, "backtest_results.json")))
        summary[tag] = {
            "params": p,
            "metrics_all": res["metrics_all"],
            "metrics_IS_2024": res["metrics_IS_2024"],
            "metrics_OOS_2025": res["metrics_OOS_2025"],
            "fee_adjusted_OOS": res["fee_adjusted_OOS"],
            "exit_reasons_OOS": res["exit_reasons_OOS"],
        }
        m, o = res["metrics_all"], res["metrics_OOS_2025"]
        print(f"[{tag}] ALL avgR={m['avg_R']:+.3f} PF={m['profit_factor']} "
              f"n={m['trades']} | OOS avgR={o['avg_R']:+.3f} PF={o['profit_factor']} "
              f"n={o['trades']} WR={o['win_rate']}% "
              f"feeAdj0.04%={res['fee_adjusted_OOS']['0.0004']['avg_R_adj']:+.3f}",
              flush=True)

        if tag == "G0_baseline_v1.1":
            g0 = summary[tag]
            ok = (g0["metrics_IS_2024"]["avg_R"] == REF_G0["metrics_IS_2024"]["avg_R"]
                  and g0["metrics_IS_2024"]["profit_factor"] == REF_G0["metrics_IS_2024"]["profit_factor"]
                  and g0["metrics_IS_2024"]["trades"] == REF_G0["metrics_IS_2024"]["trades"]
                  and g0["metrics_OOS_2025"]["avg_R"] == REF_G0["metrics_OOS_2025"]["avg_R"]
                  and g0["metrics_OOS_2025"]["profit_factor"] == REF_G0["metrics_OOS_2025"]["profit_factor"]
                  and g0["metrics_OOS_2025"]["trades"] == REF_G0["metrics_OOS_2025"]["trades"])
            summary["_reproducibility"] = {
                "baseline_matches_grid1_corrected": ok,
                "reference": REF_G0,
                "rerun_IS": g0["metrics_IS_2024"],
                "rerun_OOS": g0["metrics_OOS_2025"],
            }
            print(f"[G0] reproducibility vs grid1 corrected: {ok}", flush=True)
            if not ok:
                print("[G0] REPRODUCTION MISMATCH — STOPPING, no further combos run.",
                      flush=True)
                with open(os.path.join(GRID_DIR, "grid2_results.json"), "w") as f:
                    json.dump(summary, f, indent=1)
                return 1

    def passes(s):
        o = s["metrics_OOS_2025"]
        fee04 = s["fee_adjusted_OOS"]["0.0004"]["avg_R_adj"]
        return (o["avg_R"] is not None and o["avg_R"] > 0
                and o["profit_factor"] is not None and o["profit_factor"] > 1
                and o["trades"] >= 30
                and fee04 is not None and fee04 > 0)

    passing = [t for t, s in summary.items()
               if not t.startswith("_") and passes(s)]
    summary["_selection"] = {
        "criterion": ("OOS avg R > 0 AND OOS PF > 1 AND OOS trades >= 30 "
                      "AND fee-adjusted OOS 0.04% > 0"),
        "passing": passing,
        "winner": (max(passing, key=lambda t: summary[t]["metrics_OOS_2025"]["avg_R"])
                   if passing else None),
        "caveat": ("OOS used for selection -> winner OOS numbers optimistic; "
                   "forward test is the true validation."),
    }
    with open(os.path.join(GRID_DIR, "grid2_results.json"), "w") as f:
        json.dump(summary, f, indent=1)

    print("\n===== GRID2 SUMMARY =====")
    for tag, s in summary.items():
        if tag.startswith("_"):
            continue
        m, o = s["metrics_all"], s["metrics_OOS_2025"]
        print(f"{tag:28s} ALL avgR {m['avg_R']:+.3f} PF {m['profit_factor']} n {m['trades']:3d} | "
              f"OOS avgR {o['avg_R']:+.3f} PF {o['profit_factor']} n {o['trades']:3d} "
              f"WR {o['win_rate']:.1f}% MDD {o['max_drawdown_R']}R "
              f"feeAdj0.04% {s['fee_adjusted_OOS']['0.0004']['avg_R_adj']:+.3f}")
    print("reproducibility (G0 == grid1 corrected):",
          summary["_reproducibility"]["baseline_matches_grid1_corrected"])
    print("passing:", passing)
    print("winner:", summary["_selection"]["winner"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
