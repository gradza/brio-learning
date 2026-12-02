#!/usr/bin/env python3
"""Screened variant of the backtest: only trade a symbol on days when it is
among the top-3 gainers (long) or bottom-3 losers (short) of the 15-symbol
universe by 24h change, with 24h quote volume > $5M — i.e. the method's
Part I screening applied on top of the Part II entry rules.

Same window (Jan-Oct 2025), same trade model, base rules
(vol=mult 1.5x-prev, avoid=on, htf=off) plus one avoid=off comparison.
"""
import csv
import io
import json
import os
import sys
import zipfile
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mk_rules as R
import backtest as B


def load_symbol_qv(sym):
    """Load klines including quote volume (column 7 of the CSV)."""
    candles = []
    for mm in B.MONTHS:
        path = os.path.join(B.DATA, f"{sym}USDT-15m-2025-{mm}.zip")
        with zipfile.ZipFile(path) as z:
            text = z.read(z.namelist()[0]).decode()
        for row in csv.reader(io.StringIO(text)):
            if not row or not row[0].isdigit():
                continue
            candles.append({"ts": int(row[0]), "o": float(row[1]),
                            "h": float(row[2]), "l": float(row[3]),
                            "c": float(row[4]), "v": float(row[5]),
                            "qv": float(row[7])})
    candles.sort(key=lambda c: c["ts"])
    out, seen = [], set()
    for c in candles:
        if c["ts"] not in seen:
            seen.add(c["ts"])
            out.append(c)
    return out


def daily_stats(candles):
    """Per UTC date: change% (last close vs first open) and quote volume."""
    days = {}
    for c in candles:
        d = datetime.fromtimestamp(c["ts"] / 1000, timezone.utc).date().isoformat()
        if d not in days:
            days[d] = {"open": c["o"], "close": c["c"], "qv": 0.0}
        days[d]["close"] = c["c"]
        days[d]["qv"] += c["qv"]
    for d, s in days.items():
        s["chg_pct"] = (s["close"] - s["open"]) / s["open"] * 100.0
    return days


def main():
    print("[screened] loading klines with quote volume...")
    data, stats = {}, {}
    for sym in B.SYMBOLS:
        data[sym] = load_symbol_qv(sym)
        stats[sym] = daily_stats(data[sym])
    dates = sorted({d for s in stats.values() for d in s})
    print(f"[screened] {len(dates)} days, {len(B.SYMBOLS)} symbols")

    # daily allowed directions
    allowed = {}  # (symbol, date) -> {'long': bool, 'short': bool}
    for d in dates:
        ranked = sorted(
            [(stats[s][d]["chg_pct"], s) for s in B.SYMBOLS if d in stats[s]],
            reverse=True)
        top3 = {s for _, s in ranked[:3]}
        bot3 = {s for _, s in ranked[-3:]}
        for s in B.SYMBOLS:
            vol_ok = d in stats[s] and stats[s][d]["qv"] > 5_000_000
            allowed[(s, d)] = {"long": vol_ok and s in top3,
                               "short": vol_ok and s in bot3}

    for avoid_on in (True, False):
        all_trades = []
        per_symbol = {}
        for sym in B.SYMBOLS:
            candles = data[sym]
            closes = [c["c"] for c in candles]
            ema21 = R.ema(closes)
            atr14 = R.atr(candles)
            evs = []
            for i in range(21, len(candles)):
                d = datetime.fromtimestamp(candles[i]["ts"] / 1000,
                                           timezone.utc).date().isoformat()
                for direction in ("long", "short"):
                    if not allowed[(sym, d)][direction]:
                        continue
                    ev = R.evaluate(candles, i, direction, ema21, atr14,
                                    vol_mode="mult", avoid_on=avoid_on)
                    if not ev["passed"]:
                        continue
                    lv = R.compute_levels(candles, i, direction, ema21)
                    evs.append({"symbol": sym, "i": i, "direction": direction,
                                "entry": lv["entry"], "sl": lv["sl"],
                                "tp1": lv["tp1"], "risk": lv["risk"]})
            tr = B.simulate_events(evs, candles)
            per_symbol[sym] = len(tr)
            all_trades.extend(tr)
        m = B.metrics(all_trades)
        print(f"[screened] avoid={'on' if avoid_on else 'off'}: {m['trades']} trades, "
              f"win {m['win_rate']}%, avg {m['avg_R']}R, PF {m['profit_factor']}, "
              f"MDD {m['max_drawdown_R']}R, total {m['total_R']}R")
        print(f"           per-symbol: {per_symbol}")
        with open(os.path.join(B.WORKDIR,
                               f"backtest_screened_avoid_{'on' if avoid_on else 'off'}.json"),
                  "w") as f:
            json.dump({"variant": f"screened top3/bottom3 vol=mult avoid={'on' if avoid_on else 'off'} htf=off",
                       "metrics": m, "per_symbol_trades": per_symbol,
                       "trades": all_trades}, f)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
