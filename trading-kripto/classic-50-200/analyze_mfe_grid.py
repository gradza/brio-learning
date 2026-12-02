#!/usr/bin/env python3
"""Aggregate MFE/ATH + grid results for the report (one-off analysis)."""
import json
import statistics

W = "/home/hatch/workspace/brio-belajar/trading-kripto/classic-50-200/"
mfe = json.load(open(W + "backtest_mfe_ath_results.json"))
grid = json.load(open(W + "backtest_mfe_grid_results.json"))


def med(xs):
    return round(statistics.median(xs), 2) if xs else None


def mean(xs):
    return round(statistics.mean(xs), 2) if xs else None


print("=== MFE/MAE aggregates (EMA) ===")
for label in ["sltp", "textbook", "textbook_open"]:
    rows = [r for r in mfe["ema"] if r["trade_set"] == label]
    print(f"{label}: n={len(rows)}")
    print(f"  MFE %: median {med([r['mfe_pct'] for r in rows])} "
          f"mean {mean([r['mfe_pct'] for r in rows])} "
          f"max {max(r['mfe_pct'] for r in rows)}")
    print(f"  MFE R: median {med([r['mfe_R'] for r in rows])} "
          f"mean {mean([r['mfe_R'] for r in rows])}")
    print(f"  MAE %: median {med([r['mae_pct'] for r in rows])} "
          f"mean {mean([r['mae_pct'] for r in rows])}")
    print(f"  MAE R: median {med([r['mae_R'] for r in rows])}")
    print(f"  MFE>=2R: {sum(1 for r in rows if (r['mfe_R'] or 0) >= 2)}/{len(rows)}  "
          f"MFE>=1R: {sum(1 for r in rows if (r['mfe_R'] or 0) >= 1)}/{len(rows)}  "
          f"MFE>0: {sum(1 for r in rows if r['mfe_pct'] > 0)}/{len(rows)}")
    print(f"  days to MFE: median {med([r['days_to_mfe'] for r in rows])}")

print("=== ATH aggregates (EMA entries, sltp set n=29) ===")
rows = [r for r in mfe["ema"] if r["trade_set"] == "sltp"]
aths = [r["ath"] for r in rows if r["ath"]]
print(f"new ATH after entry: {sum(1 for a in aths if a['new_ath'])}/{len(aths)}")
pk = [a["peak_pct_from_entry"] for a in aths]
print(f"peak % from entry: median {med(pk)} mean {mean(pk)} max {max(pk)}")
print(f"days entry->peak: median {med([a['days_entry_to_peak'] for a in aths])}")
print(f"retrace after peak (to now): median "
      f"{med([a['retrace_after_peak_pct'] for a in aths])}%")
print(f"now vs peak: median {med([a['now_vs_peak_pct'] for a in aths])}% | "
      f"now vs entry: median {med([a['now_vs_entry_pct'] for a in aths])}% | "
      f"still above entry now: {sum(1 for a in aths if a['now_vs_entry_pct'] > 0)}/{len(aths)}")
print(f"Oct31 vs peak (pre-crash): median "
      f"{med([a['oct31_vs_peak_pct'] for a in aths if a['oct31_vs_peak_pct'] is not None])}%")
print(f"low after peak vs entry: median "
      f"{med([a['low_after_peak_vs_entry_pct'] for a in aths])}% | "
      f"went back below entry after peak: "
      f"{sum(1 for a in aths if a['low_after_peak_vs_entry_pct'] < 0)}/{len(aths)}")
print("ATH excess over pre-ATH (new ATH only):",
      [round(a["ath_excess_pct"], 1) for a in aths if a["new_ath"]])

print("=== ATH aggregates (SMA entries, sltp set n=33) ===")
rows = [r for r in mfe["sma"] if r["trade_set"] == "sltp"]
aths = [r["ath"] for r in rows if r["ath"]]
print(f"new ATH: {sum(1 for a in aths if a['new_ath'])}/{len(aths)} | "
      f"peak % median {med([a['peak_pct_from_entry'] for a in aths])} | "
      f"days to peak median {med([a['days_entry_to_peak'] for a in aths])} | "
      f"retrace median {med([a['retrace_after_peak_pct'] for a in aths])}% | "
      f"now vs entry median {med([a['now_vs_entry_pct'] for a in aths])}%")

print()
print("=== GRID: key combos EMA ===")


def show(kind, sl, tp, dc, trail, to):
    for r in grid[kind]:
        if (r["sl_mode"] == sl and r["tp_mult"] == tp and r["dc_exit"] == dc
                and r["trailing_pct"] == trail and r["timeout_days"] == to):
            print(f"  {kind} SL {sl} TP {tp} DC {dc} trail {trail} TO {to}: "
                  f"n={r['trades']} win {r['win_rate_pct']}% "
                  f"avg {r['avg_return_pct']:+.2f}% "
                  f"total {r['total_return_sum_pct']:+.1f}% "
                  f"comp {r['compounded_portfolio_return_pct']:+.2f}% "
                  f"PF {r['profit_factor']} MDD {r['max_drawdown_pct']}% "
                  f"hold {r['avg_hold_days']}d reasons {r['close_reasons']}")
            return r
    print(f"  {kind} SL {sl} TP {tp} DC {dc} trail {trail} TO {to}: NOT FOUND")


show("ema", "1x", 2.0, True, None, 90)    # baseline
show("ema", "none", None, True, None, 90)  # textbook
show("ema", "1x", 1.0, True, None, 90)
show("ema", "1x", 1.5, True, None, 90)
show("ema", "1x", 3.0, True, None, 90)
show("ema", "1x", None, True, None, 90)
show("ema", "2x", 2.0, True, None, 90)
show("ema", "3x", 2.0, True, None, 90)
show("ema", "ma200", 2.0, True, None, 90)
show("ema", "none", 2.0, True, None, 90)
show("ema", "2x", None, True, None, 90)
show("ema", "3x", None, True, None, 90)
show("ema", "ma200", None, True, None, 90)
show("ema", "none", None, False, None, 90)
show("ema", "1x", 2.0, False, None, 90)
print("--- trailing (EMA, SL 1x, no TP, TO 90) ---")
for t in [10, 20, 30]:
    show("ema", "1x", None, True, t, 90)
print("--- trailing (EMA, no SL, no TP, TO 90) ---")
for t in [10, 20, 30]:
    show("ema", "none", None, True, t, 90)
print("--- trailing no-timeout (EMA, SL 1x) ---")
for t in [10, 20, 30]:
    show("ema", "1x", None, True, t, None)
print("--- SMA baseline + textbook + best trailing ---")
show("sma", "1x", 2.0, True, None, 90)
show("sma", "none", None, True, None, 90)
show("sma", "1x", None, True, 20, 90)
show("sma", "none", None, True, 10, 90)
