#!/usr/bin/env python3
"""Backtest for the mkbijaksana DAILY method (method #2) — bullish engulfing, spot, long only.

Data: OKX spot 1Dutc candles via /api/v5/market/history-candles (public, no key),
same source/instrument as the live scanner. 1Dutc = 00:00 UTC = 07:00 WIB.
(Plain bar=1D aligns to 00:00 UTC+8 — the day-boundary bug fixed 23 Nov 2026;
old 1D data kept under data/daily/, corrected data under data/daily_utc/.)
Window 1 Jan 2024 – 31 Oct 2025.
Symbols: BTC, ETH, SOL + 12 liquid alts (same 15 as method #1).
Crash data 20–21 Nov 2026 excluded (outside the window — stated, no effect).

Model: signal on the close of daily candle d (strict/relaxed engulfing);
entry at close of d (optimistic — assumes fill at signal close, same
simplification as method #1's backtest; the live paper ledger uses a
pending-fill stage instead). Exit on the first subsequent daily candle whose
low <= SL (-1R) or high >= TP (+2R/+3R); both on one candle -> SL wins.
Timeout 14 days -> close at market. Max 2 concurrent positions (base).

Variants: engulfing strict vs relaxed; TP 2R vs 3R; SL buffer 0 vs 0.5%;
max 2 positions vs uncapped. Fee analysis separate (spot 0.1% / 0.2% round-trip).

Outputs: backtest_results.json, backtest_trades_<variant>.json, BACKTEST-REPORT.md
is written separately from these numbers.
"""
import json
import math
import os
import sys
import time
from datetime import datetime, timedelta, timezone

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import daily_rules as R

WORKDIR = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(WORKDIR, "data", "daily_utc")  # corrected 1Dutc data (old 1D kept in data/daily/)
WIB = timezone(timedelta(hours=7))

SYMBOLS = ["BTC", "ETH", "SOL", "XRP", "DOGE", "ADA", "LINK", "AVAX",
           "LTC", "DOT", "NEAR", "ATOM", "UNI", "ARB", "OP"]
START_TS = int(datetime(2024, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
END_TS = int(datetime(2025, 10, 31, 23, 59, 59, tzinfo=timezone.utc).timestamp() * 1000)
HIST_URL = "https://www.okx.com/api/v5/market/history-candles"

VARIANTS = [
    {"name": "base_strict_tp2r_sl0_max2", "engulfing": "strict", "tp_mult": 2.0,
     "sl_buffer": 0.0, "max_pos": 2},
    {"name": "relaxed_tp2r_sl0_max2", "engulfing": "relaxed", "tp_mult": 2.0,
     "sl_buffer": 0.0, "max_pos": 2},
    {"name": "strict_tp3r_sl0_max2", "engulfing": "strict", "tp_mult": 3.0,
     "sl_buffer": 0.0, "max_pos": 2},
    {"name": "strict_tp15r_sl0_max2", "engulfing": "strict", "tp_mult": 1.5,
     "sl_buffer": 0.0, "max_pos": 2},
    {"name": "strict_tp2r_slbuf05_max2", "engulfing": "strict", "tp_mult": 2.0,
     "sl_buffer": R.SL_BUFFER, "max_pos": 2},
    {"name": "strict_tp2r_sl0_uncapped", "engulfing": "strict", "tp_mult": 2.0,
     "sl_buffer": 0.0, "max_pos": None},
    {"name": "relaxed_tp3r_sl0_max2", "engulfing": "relaxed", "tp_mult": 3.0,
     "sl_buffer": 0.0, "max_pos": 2},
]


def http_get(url, params=None, timeout=20, retries=2):
    last = None
    for _ in range(retries + 1):
        try:
            r = requests.get(url, params=params, timeout=timeout)
            r.raise_for_status()
            return r.json()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(1)
    raise RuntimeError(f"GET {url} failed after retries: {last}")


def fetch_history(symbol):
    """OKX spot 1D candles back to START_TS. Cached under data/daily/<SYM>.json."""
    path = os.path.join(DATA, f"{symbol}.json")
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    inst_id = f"{symbol}-USDT"
    all_c = []
    after = None
    while True:
        params = {"instId": inst_id, "bar": "1Dutc", "limit": "100"}
        if after:
            params["after"] = str(after)
        data = http_get(HIST_URL, params=params)
        rows = data.get("data", [])
        if not rows:
            break
        for row in rows:
            ts = int(row[0])
            if START_TS <= ts <= END_TS:
                all_c.append({"ts": ts, "o": float(row[1]), "h": float(row[2]),
                              "l": float(row[3]), "c": float(row[4]),
                              "v": float(row[5])})
        oldest = int(rows[-1][0])
        if oldest <= START_TS or len(rows) < 100:
            break
        after = oldest
        time.sleep(0.15)
    all_c.sort(key=lambda c: c["ts"])
    with open(path, "w") as f:
        json.dump(all_c, f)
    return all_c


def simulate(all_candles, cfg):
    """Portfolio simulation, chronological over the union of dates.

    all_candles: {symbol: [candles]}. Returns list of trade dicts.
    """
    # index candles by date (ts) per symbol
    by_ts = {}
    for sym, cl in all_candles.items():
        by_ts[sym] = {c["ts"]: c for c in cl}
    by_date = {}
    for sym, cl in all_candles.items():
        for i, c in enumerate(cl):
            by_date.setdefault(c["ts"], {})[sym] = (cl, i)
    dates = sorted(by_date.keys())
    trades = []
    open_pos = []  # dicts with symbol, entry, sl, tp, risk, entry_ts, entry_idx
    skipped_for_cap = 0
    for d in dates:
        # 1) exits for open positions using today's candle
        still_open = []
        for p in open_pos:
            today = by_ts[p["symbol"]].get(d)
            if today is None:
                still_open.append(p)
                continue
            sl_hit = today["l"] <= p["sl"]
            tp_hit = today["h"] >= p["tp"]
            days_held = (d - p["entry_ts"]) // 86400000
            if sl_hit and tp_hit:
                outcome, reason = -1.0, "sl"
            elif sl_hit:
                outcome, reason = -1.0, "sl"
            elif tp_hit:
                outcome, reason = p["tp_mult"], "tp"
            elif days_held >= R.TIMEOUT_DAYS:
                outcome, reason = (today["c"] - p["entry"]) / p["risk"], "timeout_14d"
                outcome = round(outcome, 4)
            else:
                still_open.append(p)
                continue
            trades.append({**p, "close_ts": d, "close_reason": reason,
                           "outcome_R": outcome, "days_held": days_held,
                           "close_price": p["sl"] if reason == "sl" else
                           (p["tp"] if reason == "tp" else today["c"])})
        open_pos = still_open

        # 2) new signals on today's closed candle
        sigs = []
        for sym, (cl, i) in by_date[d].items():
            if i < 1:
                continue
            ev = R.evaluate(cl, i, engulfing_mode=cfg["engulfing"])
            if ev:
                lv = R.compute_levels(cl[i], tp_mult=cfg["tp_mult"],
                                      sl_buffer=cfg["sl_buffer"])
                sigs.append({"symbol": sym, "entry_ts": d, "entry_idx": i,
                             "entry": lv["entry"], "sl": lv["sl"], "tp": lv["tp"],
                             "tp_mult": cfg["tp_mult"], "risk": lv["risk"],
                             "risk_pct": lv["risk_pct"],
                             "body_ratio": ev["metrics"]["body_ratio"]})
        sigs.sort(key=lambda s: s["body_ratio"], reverse=True)
        for s in sigs:
            if cfg["max_pos"] is not None and len(open_pos) >= cfg["max_pos"]:
                skipped_for_cap += 1
                continue
            open_pos.append({**s, "status": "open"})
    # close leftovers at last candle close
    last_d = dates[-1]
    for p in open_pos:
        cl = all_candles[p["symbol"]]
        last = cl[-1]
        outcome = round((last["c"] - p["entry"]) / p["risk"], 4)
        trades.append({**p, "close_ts": last_d, "close_reason": "end_of_data",
                       "outcome_R": outcome, "days_held": (last_d - p["entry_ts"]) // 86400000,
                       "close_price": last["c"]})
    return trades, skipped_for_cap


def metrics(trades):
    n = len(trades)
    if n == 0:
        return {"trades": 0}
    wins = [t for t in trades if t["outcome_R"] > 0]
    losses = [t for t in trades if t["outcome_R"] < 0]
    total_r = sum(t["outcome_R"] for t in trades)
    gross_win = sum(t["outcome_R"] for t in wins)
    gross_loss = -sum(t["outcome_R"] for t in losses)
    # max drawdown on cumulative R curve (chronological by close)
    cum, peak, mdd = 0.0, 0.0, 0.0
    for t in sorted(trades, key=lambda x: x["close_ts"]):
        cum += t["outcome_R"]
        peak = max(peak, cum)
        mdd = max(mdd, peak - cum)
    return {
        "trades": n,
        "wins": len(wins),
        "win_rate_pct": round(len(wins) / n * 100, 2),
        "avg_R": round(total_r / n, 4),
        "total_R": round(total_r, 2),
        "profit_factor": round(gross_win / gross_loss, 3) if gross_loss > 0 else None,
        "max_drawdown_R": round(mdd, 2),
        "avg_risk_pct": round(sum(t["risk_pct"] for t in trades) / n, 2),
        "avg_hold_days": round(sum(t["days_held"] for t in trades) / n, 2),
        "timeouts": len([t for t in trades if t["close_reason"] == "timeout_14d"]),
    }


def fee_adjusted_avg_R(trades, fee_roundtrip_pct):
    """Mean fee cost in R per trade = round-trip fee % / risk %; subtract from avg R."""
    if not trades:
        return None
    costs = [fee_roundtrip_pct / t["risk_pct"] for t in trades if t["risk_pct"] > 0]
    avg_r = sum(t["outcome_R"] for t in trades) / len(trades)
    return round(avg_r - sum(costs) / len(costs), 4)


def main():
    os.makedirs(DATA, exist_ok=True)
    print("[bt] downloading OKX spot 1Dutc history 2024-01-01..2025-10-31 ...")
    all_candles = {}
    for sym in SYMBOLS:
        cl = fetch_history(sym)
        all_candles[sym] = cl
        print(f"[bt] {sym}: {len(cl)} daily candles "
              f"({datetime.fromtimestamp(cl[0]['ts']/1000, WIB).date()} .. "
              f"{datetime.fromtimestamp(cl[-1]['ts']/1000, WIB).date()})" if cl else f"[bt] {sym}: NO DATA")
        time.sleep(0.15)
    # sanity: verify one engulfing by hand on BTC (first signal found)
    results = {}
    for cfg in VARIANTS:
        trades, skipped = simulate(all_candles, cfg)
        m = metrics(trades)
        m["skipped_for_max_pos"] = skipped
        m["fee_adj_avg_R_0.1pct"] = fee_adjusted_avg_R(trades, 0.1)
        m["fee_adj_avg_R_0.2pct"] = fee_adjusted_avg_R(trades, 0.2)
        results[cfg["name"]] = m
        with open(os.path.join(WORKDIR, f"backtest_trades_{cfg['name']}.json"), "w") as f:
            json.dump(trades, f, indent=1)
        print(f"[bt] {cfg['name']}: {m}")
    with open(os.path.join(WORKDIR, "backtest_results.json"), "w") as f:
        json.dump(results, f, indent=1)
    # show first 5 base trades for manual verification
    with open(os.path.join(WORKDIR, "backtest_trades_base_strict_tp2r_sl0_max2.json")) as f:
        base_trades = json.load(f)
    print("[bt] first 5 base trades (verify by hand):")
    for t in base_trades[:5]:
        print(f"  {t['symbol']} entry {t['entry']:.6g} SL {t['sl']:.6g} TP {t['tp']:.6g} "
              f"risk {t['risk_pct']:.2f}% -> {t['close_reason']} {t['outcome_R']:+.2f}R "
              f"held {t['days_held']}d body_ratio {t['body_ratio']:.2f}")
    print("[bt] DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
