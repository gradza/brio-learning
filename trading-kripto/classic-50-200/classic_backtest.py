#!/usr/bin/env python3
"""Backtest for the classic 50/200 MA-crossover method (benchmark).

Variants: (a) EMA 50/200, (b) SMA 50/200. Daily, LONG-ONLY.
Data: Binance UM 1d klines ASLI dari arsip publik data.binance.vision
(monthly zips, Jun 2023 - Okt 2025), UTC-aligned (open 00:00 UTC).
Warmup Jun-Dec 2023 supplies the 200-day MA; evaluation window
1 Jan 2024 - 31 Okt 2025 (15 simbol yang sama dengan metode #1/#MTF).
Crash 20-21 Nov 2026 excluded (outside the window).

Model: golden cross detected on the close of daily candle d
(MA50(d) > MA200(d) and MA50(d-1) <= MA200(d-1)); entry at close of d
(optimistic fill assumption, same as methods #1/MTF/#2).
SL = low of the cross candle; TP1 = 2R; exit on the first subsequent day
whose low <= SL (-1R) or high >= TP (+2R) — SL wins ties — or on a
death-cross close (exit at that day's close, outcome in R), or on
timeout 90 days (close at market). One position per symbol.
Fee analysis separate (spot 0.1% round-trip primary; 0.02% for direct
comparison with the perp-based methods).

Outputs: backtest_results.json, backtest_trades_<variant>.json.
BACKTEST-REPORT.md is written separately from these numbers.
"""
import json
import math
import os
import sys
from datetime import datetime, timezone, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classic_rules as R

WORKDIR = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(WORKDIR, "data")
WIB = timezone(timedelta(hours=7))

SYMBOLS = ["BTC", "ETH", "SOL", "XRP", "DOGE", "ADA", "LINK", "AVAX",
           "LTC", "DOT", "NEAR", "ATOM", "UNI", "ARB", "OP"]
START_TS = int(datetime(2024, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
END_TS = int(datetime(2025, 10, 31, 23, 59, 59, tzinfo=timezone.utc).timestamp() * 1000)
TP_MULT = 2.0
TIMEOUT_DAYS = 90

VARIANTS = [
    {"name": "ema50_200", "kind": "ema"},
    {"name": "sma50_200", "kind": "sma"},
]


def load(symbol):
    with open(os.path.join(DATA, f"{symbol}.json")) as f:
        return json.load(f)


def simulate(all_candles, kind):
    """Chronological simulation over the union of dates. Returns (trades, n_signals)."""
    by_ts = {}
    for sym, cl in all_candles.items():
        by_ts[sym] = {c["ts"]: c for c in cl}
    by_date = {}
    mas = {}
    for sym, cl in all_candles.items():
        closes = [c["c"] for c in cl]
        mas[sym] = R.compute_mas(closes, kind)
        for i, c in enumerate(cl):
            by_date.setdefault(c["ts"], {})[sym] = (cl, i)
    dates = sorted(by_date.keys())
    trades = []
    open_pos = []
    n_signals = 0
    for d in dates:
        # 1) exits for open positions using today's candle
        still_open = []
        for p in open_pos:
            today = by_ts[p["symbol"]].get(d)
            if today is None:
                still_open.append(p)
                continue
            idx = next(i for i, c in enumerate(all_candles[p["symbol"]]) if c["ts"] == d)
            sl_hit = today["l"] <= p["sl"]
            tp_hit = today["h"] >= p["tp"]
            days_held = (d - p["entry_ts"]) // 86400000
            dc = R.cross_on_day(mas[p["symbol"]][0], mas[p["symbol"]][1], idx)
            if sl_hit and tp_hit:
                outcome, reason, px = -1.0, "sl", p["sl"]
            elif sl_hit:
                outcome, reason, px = -1.0, "sl", p["sl"]
            elif tp_hit:
                outcome, reason, px = p["tp_mult"], "tp", p["tp"]
            elif dc == "death":
                outcome = round((today["c"] - p["entry"]) / p["risk"], 4)
                reason, px = "death_cross", today["c"]
            elif days_held >= TIMEOUT_DAYS:
                outcome = round((today["c"] - p["entry"]) / p["risk"], 4)
                reason, px = "timeout_90d", today["c"]
            else:
                still_open.append(p)
                continue
            trades.append({**p, "close_ts": d, "close_reason": reason,
                           "outcome_R": outcome, "days_held": days_held,
                           "close_price": px})
        open_pos = still_open

        # 2) new signals on today's closed candle (window only)
        if not (START_TS <= d <= END_TS):
            continue
        for sym, (cl, i) in by_date[d].items():
            if R.cross_on_day(mas[sym][0], mas[sym][1], i) != "golden":
                continue
            n_signals += 1
            if any(p["symbol"] == sym for p in open_pos):
                continue  # cannot happen (fast already above slow), guard anyway
            lv = R.compute_levels(cl[i], tp_mult=TP_MULT)
            if lv is None:
                continue  # zero-risk cross candle (low == close)
            open_pos.append({"symbol": sym, "entry_ts": d, "entry_idx": i,
                             "entry": lv["entry"], "sl": lv["sl"], "tp": lv["tp"],
                             "tp_mult": TP_MULT, "risk": lv["risk"],
                             "risk_pct": lv["risk_pct"], "status": "open",
                             "ma50": mas[sym][0][i], "ma200": mas[sym][1][i]})
    # close leftovers at last candle close
    last_d = dates[-1]
    for p in open_pos:
        cl = all_candles[p["symbol"]]
        last = cl[-1]
        outcome = round((last["c"] - p["entry"]) / p["risk"], 4)
        trades.append({**p, "close_ts": last_d, "close_reason": "end_of_data",
                       "outcome_R": outcome,
                       "days_held": (last_d - p["entry_ts"]) // 86400000,
                       "close_price": last["c"]})
    return trades, n_signals


def metrics(trades):
    n = len(trades)
    if n == 0:
        return {"trades": 0}
    wins = [t for t in trades if t["outcome_R"] > 0]
    losses = [t for t in trades if t["outcome_R"] < 0]
    total_r = sum(t["outcome_R"] for t in trades)
    gross_win = sum(t["outcome_R"] for t in wins)
    gross_loss = -sum(t["outcome_R"] for t in losses)
    mean = total_r / n
    var = sum((t["outcome_R"] - mean) ** 2 for t in trades) / max(n - 1, 1)
    se = math.sqrt(var / n) if n > 1 else None
    cum, peak, mdd = 0.0, 0.0, 0.0
    for t in sorted(trades, key=lambda x: x["close_ts"]):
        cum += t["outcome_R"]
        peak = max(peak, cum)
        mdd = max(mdd, peak - cum)
    reasons = {}
    for t in trades:
        reasons[t["close_reason"]] = reasons.get(t["close_reason"], 0) + 1
    return {
        "trades": n,
        "wins": len(wins),
        "win_rate_pct": round(len(wins) / n * 100, 2),
        "avg_R": round(mean, 4),
        "se_avg_R": round(se, 4) if se is not None else None,
        "z_vs_0": round(mean / se, 2) if se else None,
        "ci95_low": round(mean - 1.96 * se, 4) if se else None,
        "ci95_high": round(mean + 1.96 * se, 4) if se else None,
        "total_R": round(total_r, 2),
        "profit_factor": round(gross_win / gross_loss, 3) if gross_loss > 0 else None,
        "max_drawdown_R": round(mdd, 2),
        "avg_risk_pct": round(sum(t["risk_pct"] for t in trades) / n, 2),
        "avg_hold_days": round(sum(t["days_held"] for t in trades) / n, 2),
        "close_reasons": reasons,
    }


def fee_adjusted_avg_R(trades, fee_roundtrip_pct):
    """Mean fee cost in R per trade = round-trip fee % / risk %; subtract from avg R."""
    if not trades:
        return None
    costs = [fee_roundtrip_pct / t["risk_pct"] for t in trades if t["risk_pct"] > 0]
    avg_r = sum(t["outcome_R"] for t in trades) / len(trades)
    return round(avg_r - sum(costs) / len(costs), 4)


def main():
    print("[bt] loading Binance 1d klines Jun 2023 - Oct 2025 ...")
    all_candles = {}
    for sym in SYMBOLS:
        cl = load(sym)
        all_candles[sym] = cl
        print(f"[bt] {sym}: {len(cl)} daily candles "
              f"({datetime.fromtimestamp(cl[0]['ts']/1000, WIB).date()} .. "
              f"{datetime.fromtimestamp(cl[-1]['ts']/1000, WIB).date()})")
    results = {}
    for cfg in VARIANTS:
        trades, n_signals = simulate(all_candles, cfg["kind"])
        m = metrics(trades)
        m["golden_cross_signals_in_window"] = n_signals
        m["fee_adj_avg_R_0.02pct"] = fee_adjusted_avg_R(trades, 0.02)
        m["fee_adj_avg_R_0.1pct"] = fee_adjusted_avg_R(trades, 0.1)
        results[cfg["name"]] = m
        with open(os.path.join(WORKDIR, f"backtest_trades_{cfg['name']}.json"), "w") as f:
            json.dump(trades, f, indent=1)
        print(f"[bt] {cfg['name']}: {m}")
        print(f"[bt] first trades {cfg['name']}:")
        for t in trades[:6]:
            print(f"  {t['symbol']} entry {t['entry']:.6g} SL {t['sl']:.6g} TP {t['tp']:.6g} "
                  f"risk {t['risk_pct']:.2f}% -> {t['close_reason']} {t['outcome_R']:+.2f}R "
                  f"held {t['days_held']}d")
    with open(os.path.join(WORKDIR, "backtest_results.json"), "w") as f:
        json.dump(results, f, indent=1)
    print("[bt] DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
