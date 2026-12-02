"""Fee-adjusted expectancy + hold stats for the screened variants."""
import json, os, statistics

WD = os.path.dirname(os.path.abspath(__file__))
for name in ("backtest_screened_avoid_on.json", "backtest_screened_avoid_off.json"):
    d = json.load(open(os.path.join(WD, name)))
    tr = d["trades"]
    rps, holds = [], []
    for t in tr:
        rps.append(abs(t["entry"] - t["sl"]) / t["entry"] * 100)
        holds.append((t["exit_ts"] - t["entry_ts"]) / 900000)
    print(f"{name}: {len(tr)} trades, win {d['metrics']['win_rate']}%, "
          f"avg {d['metrics']['avg_R']}R, PF {d['metrics']['profit_factor']}, "
          f"MDD {d['metrics']['max_drawdown_R']}R")
    print(f"  risk/trade: mean {statistics.mean(rps):.3f}% median {statistics.median(rps):.3f}%")
    print(f"  hold: mean {statistics.mean(holds):.1f} candles ({statistics.mean(holds)*0.25:.1f}h) "
          f"median {statistics.median(holds):.0f}")
    for fee in (0.02, 0.04, 0.05):
        adj = [t["outcome_R"] - fee / rp for t, rp in zip(tr, rps)]
        print(f"  fee {fee:.2f}% round-trip -> avg R {statistics.mean(adj):+.3f} "
              f"(mean cost {fee/statistics.mean(rps):.3f}R, worst-decile cost "
              f"{fee/sorted(rps)[len(rps)//10]:.2f}R)")
    # drawdown in capital terms at 1% risk/trade
    print(f"  MDD at 1% risk/trade = {d['metrics']['max_drawdown_R']:.0f}% of capital; "
          f"at 0.25% risk = {d['metrics']['max_drawdown_R']*0.25:.0f}%")
