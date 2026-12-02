"""Verify backtest correctness + fee-adjusted expectancy (base variant)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mk_rules as R
import backtest as B

# 1. EMA sanity: ema()[20] must equal SMA of first 21 closes
candles = B.load_symbol("BTC")
closes = [c["c"] for c in candles]
e = R.ema(closes)
sma21 = sum(closes[:21]) / 21
print(f"EMA check: ema[20]={e[20]:.4f} vs SMA21={sma21:.4f} -> {'OK' if abs(e[20]-sma21) < 1e-9 else 'MISMATCH'}")
print(f"EMA None before index 20: {all(x is None for x in e[:20])}")

# 2. Hand-check first long signal (base variant rules)
ema21 = R.ema(closes)
atr14 = R.atr(candles)
found = None
for i in range(21, len(candles)):
    ev = R.evaluate(candles, i, "long", ema21, atr14, vol_mode="mult", avoid_on=True)
    if ev["passed"]:
        found = (i, ev)
        break
i, ev = found
c = candles[i]
lv = R.compute_levels(candles, i, "long", ema21)
print(f"\nFirst BTC long signal @ candle {i} ts={c['ts']}")
print(f"  candle O={c['o']} H={c['h']} L={c['l']} C={c['c']} V={c['v']:.2f} EMA21={ema21[i]:.2f} ATR={atr14[i]:.2f}")
print(f"  metrics: {ev['metrics']}")
print(f"  levels: entry={lv['entry']} SL={lv['sl']} TP1={lv['tp1']} R={lv['risk']:.2f} ({lv['risk_pct']:.3f}%)")
print(f"  SL check: max(low={c['l']}, ema={ema21[i]:.2f}) = {max(c['l'], ema21[i]):.2f} -> {'OK' if abs(lv['sl']-max(c['l'], ema21[i]))<1e-9 else 'MISMATCH'}")
print(f"  TP1 check: entry+2R = {lv['entry']+2*lv['risk']:.2f} -> {'OK' if abs(lv['tp1']-(lv['entry']+2*lv['risk']))<1e-9 else 'MISMATCH'}")

# 3. Fee-adjusted expectancy, base variant (vol=mult, avoid=on, htf=off)
res = json.load(open(os.path.join(B.WORKDIR, "backtest_results.json")))
base = res["results"]["vol=mult avoid=on htf=off"]
print(f"\nBase variant: {base['trades']} trades, win {base['win_rate']}%, avg {base['avg_R']}R, PF {base['profit_factor']}")

# re-simulate base variant keeping per-trade risk_pct + hold length
all_trades = []
for sym in B.SYMBOLS:
    cd = B.load_symbol(sym)
    cl = [x["c"] for x in cd]
    e21 = R.ema(cl)
    a14 = R.atr(cd)
    evs = []
    for j in range(21, len(cd)):
        for direction in ("long", "short"):
            evv = R.evaluate(cd, j, direction, e21, a14, vol_mode="mult", avoid_on=True)
            if evv["passed"]:
                lv = R.compute_levels(cd, j, direction, e21)
                evs.append({"symbol": sym, "i": j, "direction": direction,
                            "entry": lv["entry"], "sl": lv["sl"], "tp1": lv["tp1"],
                            "risk": lv["risk"], "risk_pct": lv["risk_pct"]})
    tr = B.simulate_events(evs, cd)
    rp = {cd[e["i"]]["ts"]: e["risk_pct"] for e in evs}
    for t in tr:
        t["risk_pct"] = rp[t["entry_ts"]]
        t["hold_candles"] = (t["exit_ts"] - t["entry_ts"]) // 900000
    all_trades.extend(tr)

import statistics
rps = [t["risk_pct"] for t in all_trades]
holds = [t["hold_candles"] for t in all_trades]
print(f"trades analysed: {len(all_trades)}")
print(f"risk per trade: mean {statistics.mean(rps):.3f}% median {statistics.median(rps):.3f}%")
print(f"hold: mean {statistics.mean(holds):.1f} candles ({statistics.mean(holds)*0.25:.1f}h) median {statistics.median(holds)} candles")
for fee_rt in (0.02, 0.04, 0.05):
    adj = []
    for t in all_trades:
        cost_R = fee_rt / 100.0 / (t["risk_pct"] / 100.0)
        adj.append(t["outcome_R"] - cost_R)
    print(f"fee {fee_rt:.2f}% round-trip -> avg R {statistics.mean(adj):+.3f} (cost {fee_rt/statistics.mean(rps):.2f}R/trade)")
json.dump(all_trades, open(os.path.join(B.WORKDIR, "backtest_trades_base.json"), "w"))
print("saved backtest_trades_base.json")
