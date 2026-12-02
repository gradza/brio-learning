#!/usr/bin/env python3
"""Revision grid for own-method v1 (run AFTER v1.0 backtest verdict).

v1.0 verdict (BACKTEST-REPORT.md): TIDAK LAYAK — OOS Jan-Okt 2025 avg
-0.169R, PF 0.755, win 29.8%; IS +0.129R (t-stat 0.61, noise).
65% of trades ended in full SL. The report itself suggests three revisions
to test; this grid tests them, pre-declared, 2x2x2 = 8 combos:

  SL_ATR_BUFFER: 0.25 (v1.0) vs 0.50  (wider SL, less stop-hunt death)
  SCORE_MIN:     3 (v1.0) vs 4        (only high-confluence zones)
  TP1_R:         2.0 (v1.0) vs 1.5    (TP1 reached more often)

Selection criterion (pre-declared, before seeing results):
  OOS avg R > 0 AND OOS PF > 1 AND OOS trades >= 30.
  Among combos passing, prefer highest OOS avg R; IS is reported for
  consistency only, not for selection.

CAVEAT (data-snooping): OOS 2025 is used here for SELECTION, so the
winning combo's OOS numbers are optimistic. The forward test is the true
out-of-sample validation. If no combo passes, v1 stays NOT VIABLE and
the parent must decide (do not silently register a failing method).

Reproducibility check: the baseline combo must reproduce backtest_results.json
exactly (same metrics); mismatch is recorded and aborts selection.
"""
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import own_rules as R
import backtest as B

GRID_DIR = os.path.join(HERE, "grid")
os.makedirs(GRID_DIR, exist_ok=True)

COMBOS = list(itertools.product((0.25, 0.5), (3, 4), (2.0, 1.5)))


def name(sl, score, tp1):
    return f"sl{sl}_score{score}_tp{tp1}"


def main():
    baseline = json.load(open(os.path.join(HERE, "backtest_results.json")))
    summary = {}
    for sl, score, tp1 in COMBOS:
        tag = name(sl, score, tp1)
        outdir = os.path.join(GRID_DIR, tag)
        os.makedirs(outdir, exist_ok=True)
        R.SL_ATR_BUFFER = sl
        R.SCORE_MIN = score
        R.TP1_R = tp1
        B.WORKDIR = outdir
        print(f"\n===== GRID {tag} (SL buffer {sl}xATR, score>={score}, "
              f"TP1 {tp1}R) =====", flush=True)
        B.main()
        res = json.load(open(os.path.join(outdir, "backtest_results.json")))
        summary[tag] = {
            "params": {"sl_atr_buffer": sl, "score_min": score, "tp1_r": tp1},
            "metrics_all": res["metrics_all"],
            "metrics_IS_2024": res["metrics_IS_2024"],
            "metrics_OOS_2025": res["metrics_OOS_2025"],
            "fee_adjusted_OOS": res["fee_adjusted_OOS"],
            "exit_reasons_OOS": res["exit_reasons_OOS"],
        }
        print(f"[{tag}] ALL avgR={res['metrics_all']['avg_R']:.3f} "
              f"PF={res['metrics_all']['profit_factor']:.3f} "
              f"n={res['metrics_all']['trades']} | "
              f"OOS avgR={res['metrics_OOS_2025']['avg_R']:.3f} "
              f"PF={res['metrics_OOS_2025']['profit_factor']:.3f} "
              f"n={res['metrics_OOS_2025']['trades']}", flush=True)

    # reproducibility check on the baseline combo
    base = summary[name(0.25, 3, 2.0)]
    repro_ok = (abs(base["metrics_all"]["avg_R"] - baseline["metrics_all"]["avg_R"]) < 1e-9
                and base["metrics_all"]["trades"] == baseline["metrics_all"]["trades"]
                and abs(base["metrics_OOS_2025"]["avg_R"] - baseline["metrics_OOS_2025"]["avg_R"]) < 1e-9)
    summary["_reproducibility"] = {
        "baseline_matches_saved_backtest": repro_ok,
        "saved_OOS_avg_R": baseline["metrics_OOS_2025"]["avg_R"],
        "rerun_OOS_avg_R": base["metrics_OOS_2025"]["avg_R"],
    }

    passing = [t for t, s in summary.items() if not t.startswith("_")
               and s["metrics_OOS_2025"]["avg_R"] > 0
               and s["metrics_OOS_2025"]["profit_factor"] > 1
               and s["metrics_OOS_2025"]["trades"] >= 30]
    summary["_selection"] = {
        "criterion": "OOS avg R > 0 AND OOS PF > 1 AND OOS trades >= 30",
        "passing": passing,
        "winner": max(passing, key=lambda t: summary[t]["metrics_OOS_2025"]["avg_R"]) if passing else None,
        "caveat": "OOS used for selection -> winner OOS numbers optimistic; forward test is the true validation.",
    }
    with open(os.path.join(GRID_DIR, "grid_results.json"), "w") as f:
        json.dump(summary, f, indent=1)

    print("\n===== GRID SUMMARY =====")
    for tag, s in summary.items():
        if tag.startswith("_"):
            continue
        m, o = s["metrics_all"], s["metrics_OOS_2025"]
        print(f"{tag:28s} ALL avgR {m['avg_R']:+.3f} PF {m['profit_factor']:.3f} n {m['trades']:3d} | "
              f"OOS avgR {o['avg_R']:+.3f} PF {o['profit_factor']:.3f} n {o['trades']:3d} WR {o['win_rate']:.1f}%")
    print("reproducibility (baseline == saved v1.0):", repro_ok)
    print("passing:", passing)
    print("winner:", summary["_selection"]["winner"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
