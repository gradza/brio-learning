#!/usr/bin/env python3
"""Backtest of the mkbijaksana method on genuine Binance USDT-perpetual
15m klines from the public archive (data.binance.vision).

Window: 1 Jan 2025 - 31 Oct 2025 (monthly zips, cached under data/klines/).
Symbols: BTC, ETH, SOL + 12 liquid alts.
Variants (full factorial): vol_mode {mult 1.5x-prev, avg20} x avoid {on, off}
x HTF 1H-EMA21 bias {on, off} = 8 variants.

Trade model (per the plan/task spec):
  - Signal at close of candle i; entry = close[i] (limit at signal close;
    the real-world fill condition — price must return to the limit — is NOT
    modelled; this makes results mildly optimistic, stated in the report).
  - SL / TP1 (2R) from mk_rules.compute_levels.
  - Exit on first touch of TP1 or SL on subsequent candles (high/low);
    if both touch in one candle, SL wins (conservative).
  - No touch within 48h (192 candles) -> close at market (close of i+192).
  - One open position per symbol at a time; signals during an open
    position are skipped.
  - Data 20-21 Nov 2026 (crash anomaly) is outside the window by design.

Metrics per variant: trades, win rate, avg R, profit factor, max drawdown
(on the cumulative-R equity curve), expectancy (avg R/trade).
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

WORKDIR = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(WORKDIR, "data", "klines")

SYMBOLS = ["BTC", "ETH", "SOL", "XRP", "DOGE", "ADA", "LINK", "AVAX",
           "LTC", "DOT", "NEAR", "ATOM", "UNI", "ARB", "OP"]
MONTHS = ["%02d" % m for m in range(1, 11)]  # 2025-01 .. 2025-10
MAX_HOLD = 192  # 48h of 15m candles


def load_symbol(sym):
    """Load monthly zips into a chronological candle list."""
    candles = []
    for mm in MONTHS:
        path = os.path.join(DATA, f"{sym}USDT-15m-2025-{mm}.zip")
        with zipfile.ZipFile(path) as z:
            name = z.namelist()[0]
            text = z.read(name).decode()
        reader = csv.reader(io.StringIO(text))
        for row in reader:
            if not row or not row[0].isdigit():
                continue
            candles.append({"ts": int(row[0]), "o": float(row[1]),
                            "h": float(row[2]), "l": float(row[3]),
                            "c": float(row[4]), "v": float(row[5])})
    candles.sort(key=lambda c: c["ts"])
    # dedupe by ts (month boundaries can overlap by one candle)
    out, seen = [], set()
    for c in candles:
        if c["ts"] not in seen:
            seen.add(c["ts"])
            out.append(c)
    return out


def simulate_events(events, candles):
    """events: list of dicts {i, direction, entry, sl, tp1, risk}.
    Returns list of trades with outcome_R and exit reason."""
    trades = []
    last_exit_idx = -1
    for ev in events:
        i = ev["i"]
        if i <= last_exit_idx:
            continue  # position still open
        if i + MAX_HOLD >= len(candles):
            continue  # not enough candles left to resolve the trade
        entry, sl, tp1, risk = ev["entry"], ev["sl"], ev["tp1"], ev["risk"]
        direction = ev["direction"]
        outcome, reason, exit_idx, exit_price = None, None, None, None
        for j in range(i + 1, i + MAX_HOLD + 1):
            c = candles[j]
            if direction == "long":
                sl_hit = c["l"] <= sl
                tp_hit = c["h"] >= tp1
            else:
                sl_hit = c["h"] >= sl
                tp_hit = c["l"] <= tp1
            if sl_hit and tp_hit:
                outcome, reason = -1.0, "sl"
                exit_idx, exit_price = j, sl
                break
            if sl_hit:
                outcome, reason = -1.0, "sl"
                exit_idx, exit_price = j, sl
                break
            if tp_hit:
                outcome, reason = 2.0, "tp1"
                exit_idx, exit_price = j, tp1
                break
        if outcome is None:
            c = candles[i + MAX_HOLD]
            exit_idx, exit_price = i + MAX_HOLD, c["c"]
            signed = ((c["c"] - entry) / risk if direction == "long"
                      else (entry - c["c"]) / risk)
            outcome, reason = round(signed, 4), "timeout_48h"
        last_exit_idx = exit_idx
        trades.append({"symbol": ev["symbol"], "direction": direction,
                       "entry_ts": candles[i]["ts"], "entry": entry,
                       "sl": sl, "tp1": tp1, "risk": risk,
                       "exit_ts": candles[exit_idx]["ts"],
                       "exit_price": exit_price, "outcome_R": outcome,
                       "reason": reason})
    return trades


def metrics(trades):
    n = len(trades)
    if n == 0:
        return {"trades": 0, "win_rate": None, "avg_R": None,
                "profit_factor": None, "max_drawdown_R": None, "expectancy_R": None}
    wins = [t for t in trades if t["outcome_R"] > 0]
    gross_win = sum(t["outcome_R"] for t in wins)
    gross_loss = sum(-t["outcome_R"] for t in trades if t["outcome_R"] < 0)
    total = sum(t["outcome_R"] for t in trades)
    eq, peak, mdd = 0.0, 0.0, 0.0
    for t in trades:
        eq += t["outcome_R"]
        peak = max(peak, eq)
        mdd = max(mdd, peak - eq)
    return {"trades": n, "wins": len(wins),
            "win_rate": round(len(wins) / n * 100, 2),
            "avg_R": round(total / n, 3),
            "profit_factor": round(gross_win / gross_loss, 3) if gross_loss else None,
            "max_drawdown_R": round(mdd, 2),
            "expectancy_R": round(total / n, 3),
            "total_R": round(total, 2)}


def main():
    print("[backtest] loading klines (Binance UM archive, Jan-Oct 2025)...")
    data = {}
    for sym in SYMBOLS:
        data[sym] = load_symbol(sym)
        print(f"  {sym}: {len(data[sym])} candles "
              f"{datetime.fromtimestamp(data[sym][0]['ts'] / 1000, timezone.utc).date()} -> "
              f"{datetime.fromtimestamp(data[sym][-1]['ts'] / 1000, timezone.utc).date()}")

    # Precompute per symbol: indicators + signal events per (vol_mode, avoid)
    print("[backtest] computing indicators + signal events...")
    events = {}  # (sym, vol_mode, avoid_on) -> list of events
    for sym, candles in data.items():
        closes = [c["c"] for c in candles]
        ema21 = R.ema(closes)
        atr14 = R.atr(candles)
        htf = R.resample_1h(candles)
        htf_closes = [c["c"] for c in htf]
        htf_ema = R.ema(htf_closes)
        # map each 15m index to its last completed 1h candle index (two-pointer)
        htf_idx_for = []
        p = -1
        for c in candles:
            end = c["ts"] + 900000
            while p + 1 < len(htf) and htf[p + 1]["ts"] + 3600000 <= end:
                p += 1
            htf_idx_for.append(p)
        for vol_mode in ("mult", "avg20"):
            for avoid_on in (True, False):
                ev_list = []
                for i in range(21, len(candles)):
                    for direction in ("long", "short"):
                        ev = R.evaluate(candles, i, direction, ema21, atr14,
                                        vol_mode=vol_mode, avoid_on=avoid_on)
                        if not ev["passed"]:
                            continue
                        lv = R.compute_levels(candles, i, direction, ema21)
                        # HTF bias for this event
                        hi = htf_idx_for[i]
                        htf_ok = None
                        if hi is not None and hi >= 0 and htf_ema[hi] is not None:
                            hc = htf[hi]["c"]
                            htf_ok = (hc > htf_ema[hi] if direction == "long"
                                      else hc < htf_ema[hi])
                        ev_list.append({"symbol": sym, "i": i, "direction": direction,
                                        "entry": lv["entry"], "sl": lv["sl"],
                                        "tp1": lv["tp1"], "risk": lv["risk"],
                                        "htf_ok": htf_ok})
                events[(sym, vol_mode, avoid_on)] = ev_list
        n_ev = sum(len(events[(sym, vm, ao)]) for vm in ("mult", "avg20") for ao in (True, False))
        print(f"  {sym}: {n_ev} raw signal events across 4 rule combos")

    print("[backtest] simulating 8 variants...")
    results = {}
    for vol_mode in ("mult", "avg20"):
        for avoid_on in (True, False):
            for htf_on in (False, True):
                name = f"vol={vol_mode} avoid={'on' if avoid_on else 'off'} htf={'on' if htf_on else 'off'}"
                all_trades = []
                per_symbol = {}
                for sym in SYMBOLS:
                    evs = events[(sym, vol_mode, avoid_on)]
                    if htf_on:
                        evs = [e for e in evs if e["htf_ok"]]
                    tr = simulate_events(evs, data[sym])
                    per_symbol[sym] = len(tr)
                    all_trades.extend(tr)
                m = metrics(all_trades)
                results[name] = {**m, "per_symbol_trades": per_symbol}
                print(f"  {name}: {m['trades']} trades, win {m['win_rate']}%, "
                      f"avg {m['avg_R']}R, PF {m['profit_factor']}, "
                      f"MDD {m['max_drawdown_R']}R, total {m['total_R']}R")

    with open(os.path.join(WORKDIR, "backtest_results.json"), "w") as f:
        json.dump({"window": "2025-01-01..2025-10-31", "tf": "15m",
                   "source": "Binance UM klines, data.binance.vision",
                   "symbols": SYMBOLS, "results": results}, f, indent=1)
    print("[backtest] results saved to backtest_results.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
