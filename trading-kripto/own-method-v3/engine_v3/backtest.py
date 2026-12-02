#!/usr/bin/env python3
"""Backtest own-method v1 — "Brio Top-Down Confluence" (METHOD-PLAN.md).

Data: genuine Binance USDT-perp klines from data.binance.vision
(monthly zips, data/klines/). Window Jan 2024 - Oct 2025; 2023 data is
indicator warmup ONLY (never generates trades) so EMA200(D1) is defined
from 1 Jan 2024. Crash 20-21 Nov 2026 is outside the window by design.

Walk-forward: IS Jan-Dec 2024, OOS Jan-Oct 2025 (split by entry date).
Trade model (METHOD-PLAN §3):
  - Entry at close of the confirming 15M candle (limit-fill condition NOT
    modelled — mildly optimistic, stated in the report).
  - After TP1 (TP1_R): 50% closed (+0.5 x TP1_R realised), remaining SL -> breakeven.
    Remainder exits at TP2 (Fib 161.8% ext), SL-BE, or 7-day timeout.
  - SL wins on a same-candle tie (conservative); after TP1, SL-BE wins a
    tie vs TP2 (conservative).
  - No TP1/SL within 7 days (672 x 15M) -> full position closed at market.
  - 1 position per symbol, max 4 parallel, kill-switch: realised <= -2R
    in one WIB calendar day blocks new entries until the next day.
  - Risk 0.5%/trade; fees reported separately (0.02% / 0.04% round-trip).

Stdlib only. No API keys, no trading.
"""
import bisect
import csv
import io
import json
import os
import sys
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import own_rules as R

WORKDIR = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(WORKDIR, "data", "klines")

SYMBOLS = ["BTC", "ETH", "SOL", "XRP", "DOGE", "ADA", "LINK", "AVAX",
           "LTC", "DOT", "NEAR", "ATOM", "UNI", "ARB", "OP"]
WINDOW_START = datetime(2024, 1, 1, tzinfo=timezone.utc)
IS_END = datetime(2025, 1, 1, tzinfo=timezone.utc)      # entries < this = IS
WINDOW_END = datetime(2025, 11, 1, tzinfo=timezone.utc)  # entries < this
TIMEOUT_MS = 672 * 900000  # 7 days of 15M candles
MAX_PARALLEL = 4
RISK_PCT = 0.5
# --- v3 flags (set by the v3 runner; defaults = v1.1 behaviour OFF) ---
# EARLY_EXIT_EMA21: exit the full (remaining) position at market when a
# 15M candle closes back through EMA21(15M) against the trade direction.
# Rationale: SL-reversal analysis (24 Nov 2026) — ~50% of SL trades had a
# close back through EMA21 before the SL was hit; the LTF trigger that
# justified the entry is gone, so the full -1R is no longer justified.
EARLY_EXIT_EMA21 = False
# FULL_EXIT_TP1: close the whole position at TP1 (no 50% split, no TP2
# runner). Tests whether the split structure earns its keep.
FULL_EXIT_TP1 = False
METHOD_LABEL = "own-method v3 — Brio Top-Down Confluence + EMA21 invalidation exit"
WIB = timezone(timedelta(hours=7))
MS_DAY = 86400000
MS_4H = 4 * 3600000
MS_1H = 3600000


def load_series(sym, iv):
    """Load monthly zips (warmup 2023 + window) into a sorted, deduped
    chronological candle list. Warmup months: 1d full 2023, others Dec 2023."""
    months = []
    if iv == "1d":
        months += [(2023, m) for m in range(1, 13)]
    else:
        months += [(2023, 12)]
    months += [(2024, m) for m in range(1, 13)]
    months += [(2025, m) for m in range(1, 11)]
    candles = []
    missing = []
    for (y, m) in months:
        path = os.path.join(DATA, f"{sym}USDT-{iv}-{y}-{m:02d}.zip")
        if not os.path.exists(path):
            missing.append(f"{sym}-{iv}-{y}-{m:02d}")
            continue
        with zipfile.ZipFile(path) as z:
            text = z.read(z.namelist()[0]).decode()
        for row in csv.reader(io.StringIO(text)):
            if not row or not row[0].isdigit():
                continue
            candles.append({"ts": int(row[0]), "o": float(row[1]),
                            "h": float(row[2]), "l": float(row[3]),
                            "c": float(row[4]), "v": float(row[5])})
    candles.sort(key=lambda c: c["ts"])
    out, seen = [], set()
    for c in candles:
        if c["ts"] not in seen:
            seen.add(c["ts"])
            out.append(c)
    return out, missing


def last_closed_idx(closes, ts, tf_ms):
    """Index of the last candle fully closed before 15M candle open time
    ts. `closes` is the precomputed list of (candle ts + tf_ms)."""
    return bisect.bisect_right(closes, ts) - 1


def precompute_15m(swings15, n):
    """Per-index CHoCH helpers: last confirmed swing high/low prices and
    the previous swing low/high price (for lower-low / higher-high)."""
    last_hi = [None] * n
    last_lo = [None] * n
    prev_lo = [None] * n
    prev_hi = [None] * n
    his = [s for s in swings15 if s["kind"] == "high"]
    los = [s for s in swings15 if s["kind"] == "low"]
    hp = lp = 0
    cur_hi = cur_lo = None
    p_hi = p_lo = None
    for i in range(n):
        # swing at index i is confirmed only at i+2
        while hp < len(his) and his[hp]["i"] <= i - 2:
            p_hi, cur_hi = cur_hi, his[hp]["price"]
            hp += 1
        while lp < len(los) and los[lp]["i"] <= i - 2:
            p_lo, cur_lo = cur_lo, los[lp]["price"]
            lp += 1
        last_hi[i], last_lo[i] = cur_hi, cur_lo
        prev_hi[i], prev_lo[i] = p_hi, p_lo
    return {"last_hi": last_hi, "last_lo": last_lo,
            "prev_hi": prev_hi, "prev_lo": prev_lo}


def metrics(trades):
    n = len(trades)
    if n == 0:
        return {"trades": 0, "wins": 0, "win_rate": None, "avg_R": None,
                "profit_factor": None, "max_drawdown_R": None,
                "max_drawdown_pct": None, "total_R": None,
                "expectancy_R": None, "avg_hold_hours": None}
    wins = [t for t in trades if t["outcome_R"] > 0]
    gross_win = sum(t["outcome_R"] for t in wins)
    gross_loss = sum(-t["outcome_R"] for t in trades if t["outcome_R"] < 0)
    total = sum(t["outcome_R"] for t in trades)
    eq, peak, mdd = 0.0, 0.0, 0.0
    for t in sorted(trades, key=lambda x: x["exit_ts"]):
        eq += t["outcome_R"]
        peak = max(peak, eq)
        mdd = max(mdd, peak - eq)
    holds = [t["hold_hours"] for t in trades]
    return {"trades": n, "wins": len(wins),
            "win_rate": round(len(wins) / n * 100, 2),
            "avg_R": round(total / n, 3),
            "profit_factor": round(gross_win / gross_loss, 3) if gross_loss else None,
            "max_drawdown_R": round(mdd, 2),
            "max_drawdown_pct": round(mdd * RISK_PCT, 2),
            "total_R": round(total, 2),
            "expectancy_R": round(total / n, 3),
            "avg_hold_hours": round(sum(holds) / len(holds), 1)}


def fee_adjusted(trades, fee_pct):
    """Mean fee per trade in R (round-trip fee_pct of entry notional,
    divided by R) and the fee-adjusted average/total R."""
    if not trades:
        return {"fee_pct": fee_pct, "mean_fee_R": None, "avg_R_adj": None,
                "total_R_adj": None}
    fees = [fee_pct * t["entry"] / t["risk"] for t in trades if t["risk"] > 0]
    mean_fee = sum(fees) / len(fees)
    total = sum(t["outcome_R"] for t in trades)
    return {"fee_pct": fee_pct, "mean_fee_R": round(mean_fee, 4),
            "avg_R_adj": round(total / len(trades) - mean_fee, 3),
            "total_R_adj": round(total - mean_fee * len(trades), 2)}


def main():
    print("[backtest] loading klines (Binance UM archive, warmup 2023 + "
          "window Jan 2024-Oct 2025)...")
    data, missing_all = {}, []
    for sym in SYMBOLS:
        data[sym] = {}
        for iv in ("1d", "4h", "1h", "15m"):
            data[sym][iv], miss = load_series(sym, iv)
            missing_all += miss
        d = data[sym]
        print(f"  {sym}: 1d={len(d['1d'])} 4h={len(d['4h'])} "
              f"1h={len(d['1h'])} 15m={len(d['15m'])}")
    if missing_all:
        print(f"[backtest] NOTE missing archives ({len(missing_all)}): {missing_all}")

    print("[backtest] precomputing indicators...")
    pre = {}
    for sym in SYMBOLS:
        d = data[sym]
        d1, h4, h1, c15 = d["1d"], d["4h"], d["1h"], d["15m"]
        ema200_d1 = R.ema([c["c"] for c in d1], R.EMA200_PERIOD)
        sw_d1 = R.swing_fractals(d1)
        bias = [R.daily_bias(d1, ema200_d1, sw_d1, i) for i in range(len(d1))]
        ema50_h4 = R.ema([c["c"] for c in h4], R.EMA50_PERIOD)
        atr_h4 = R.atr(h4)
        sw_h4 = R.swing_fractals(h4)
        fvg_h4 = R.find_fvgs(h4)
        atr_h1 = R.atr(h1)
        sw_15 = R.swing_fractals(c15)
        ch = precompute_15m(sw_15, len(c15))
        ema21_15 = R.ema([c["c"] for c in c15], 21)
        pre[sym] = {"d1": d1, "h4": h4, "h1": h1, "c15": c15,
                    "d1_closes": [c["ts"] + MS_DAY for c in d1],
                    "h4_closes": [c["ts"] + MS_4H for c in h4],
                    "h1_closes": [c["ts"] + MS_1H for c in h1],
                    "bias": bias, "ema50_h4": ema50_h4, "atr_h4": atr_h4,
                    "sw_h4": sw_h4, "fvg_h4": fvg_h4, "atr_h1": atr_h1,
                    "sw_15": sw_15, "ch": ch, "ema21_15": ema21_15,
                    "c15_by_ts": {c["ts"]: c for c in c15},
                    "c15_idx": {c["ts"]: k for k, c in enumerate(c15)}}
        n_bias = sum(1 for b in bias if b)
        print(f"  {sym}: D1 candles with a defined bias: {n_bias}/{len(d1)}")

    timeline = sorted({c["ts"] for sym in SYMBOLS for c in data[sym]["15m"]
                       if WINDOW_START.timestamp() * 1000 <= c["ts"]
                       < WINDOW_END.timestamp() * 1000})
    print(f"[backtest] timeline: {len(timeline)} 15M steps, "
          f"{datetime.fromtimestamp(timeline[0]/1000, timezone.utc).date()} -> "
          f"{datetime.fromtimestamp(timeline[-1]/1000, timezone.utc).date()}")

    diag = Counter()
    state = {sym: {"d1_i": -1, "h4_i": -1, "h1_i": -1, "bias": None,
                   "zone": None} for sym in SYMBOLS}
    positions = {}
    trades = []
    # First-half R booked when TP1 hits: 50% of the position at TP1_R.
    # (Must be computed from R.TP1_R, never hardcoded — see close_trade.)
    TP1_HALF = 0.5 * R.TP1_R
    realised_day = defaultdict(float)

    def wib_date(ts_ms):
        return datetime.fromtimestamp(ts_ms / 1000, WIB).date().isoformat()

    def close_trade(pos, candle, ts, outcome, reason):
        day = wib_date(ts)
        # TP1 already booked TP1_HALF (= 0.5 x TP1_R) on its own day; the
        # remainder (outcome - TP1_HALF) is realised on the final close day.
        # Trades that never hit TP1 realise the full outcome now.
        # (FIX 25 Nov 2026: this used to hardcode 1.0R, which is only correct
        # when TP1_R == 2.0. For v1.1 TP1_R == 1.5 the first half is +0.75R.)
        realised_day[day] += (outcome - TP1_HALF) if pos["tp1_hit"] else outcome
        rec = {**pos, "sl": pos["sl_orig"], "exit_ts": ts,
               "exit_price": candle["c"],
               "outcome_R": outcome, "reason": reason,
               "hold_hours": round((ts - pos["entry_ts"]) / 3600000, 2),
               "period": "IS" if pos["entry_ts"] < IS_END.timestamp() * 1000 else "OOS"}
        trades.append(rec)
        diag[f"exit_{reason}"] += 1

    for ts in timeline:
        today = wib_date(ts)
        kill = realised_day[today] <= -2.0
        for sym in SYMBOLS:
            p = pre[sym]
            st = state[sym]
            candle = p["c15_by_ts"].get(ts)
            if candle is None:
                continue
            i15 = p["c15_idx"][ts]

            d1_i = last_closed_idx(p["d1_closes"], ts, MS_DAY)
            h4_i = last_closed_idx(p["h4_closes"], ts, MS_4H)
            h1_i = last_closed_idx(p["h1_closes"], ts, MS_1H)
            h4_new = h4_i != st["h4_i"]
            st["d1_i"], st["h4_i"], st["h1_i"] = d1_i, h4_i, h1_i
            if d1_i >= 0:
                st["bias"] = p["bias"][d1_i]

            # --- zone maintenance (on each new H4 close)
            if h4_new and h4_i >= 0 and st["bias"]:
                zone = st["zone"]
                if zone is not None and R.zone_invalidated(zone, p["h4"], h4_i):
                    diag["zone_invalidated"] += 1
                    st["zone"] = None
                    zone = None
                new_zone = R.build_zone(p["h4"], p["sw_h4"], p["fvg_h4"],
                                        p["ema50_h4"], p["atr_h4"], h4_i,
                                        st["bias"])
                if new_zone is None:
                    if zone is None or zone["direction"] != st["bias"]:
                        st["zone"] = None
                    # else keep existing zone (leg unchanged)
                else:
                    key = (new_zone["direction"], new_zone["leg_lo_i"],
                           new_zone["leg_hi_i"])
                    if zone is not None and (zone["direction"],
                                             zone["leg_lo_i"],
                                             zone["leg_hi_i"]) == key:
                        zone["score"], zone["score_detail"] = R.score_zone(
                            zone, p["h4"], p["sw_h4"], p["fvg_h4"],
                            p["ema50_h4"], p["atr_h4"], h4_i)
                        zone["atr_h4"] = new_zone["atr_h4"]
                        zone["asof_i"] = h4_i
                    else:
                        diag["zone_built"] += 1
                        st["zone"] = new_zone
            zone = st["zone"]
            if zone is not None and ts - zone["leg_formed_ts"] > R.ZONE_TTL_HOURS * 3600 * 1000:
                diag["zone_expired_ttl"] += 1
                st["zone"] = None
                zone = None

            # --- update open position on this candle
            pos = positions.get(sym)
            if pos is not None:
                direction = pos["direction"]
                closed = False
                if not pos["tp1_hit"]:
                    sl_hit = candle["l"] <= pos["sl"] if direction == "long" \
                        else candle["h"] >= pos["sl"]
                    tp_hit = candle["h"] >= pos["tp1"] if direction == "long" \
                        else candle["l"] <= pos["tp1"]
                    if sl_hit:  # SL wins ties (conservative)
                        close_trade(pos, candle, ts, -1.0, "sl")
                        closed = True
                    elif tp_hit:
                        if FULL_EXIT_TP1:
                            # v3c: whole position out at TP1, no split/TP2.
                            close_trade(pos, candle, ts, R.TP1_R, "tp1_full")
                            closed = True
                            diag["tp1_full"] += 1
                        else:
                            realised_day[today] += TP1_HALF
                            pos["tp1_hit"] = True
                            pos["tp1_ts"] = ts
                            pos["sl"] = pos["entry"]  # breakeven
                            diag["tp1_hit"] += 1
                    elif ts - pos["entry_ts"] > TIMEOUT_MS:
                        signed = ((candle["c"] - pos["entry"]) / pos["risk"]
                                  if direction == "long" else
                                  (pos["entry"] - candle["c"]) / pos["risk"])
                        close_trade(pos, candle, ts, round(signed, 4), "timeout")
                        closed = True
                    # v3 early (invalidation) exit: 15M close back through
                    # EMA21(15M) against the trade — only while TP1 not hit.
                    # Checked AFTER SL/TP/timeout on the same candle, so the
                    # conservative tie rules above still win.
                    if (not closed and EARLY_EXIT_EMA21
                            and not pos["tp1_hit"]):
                        e21 = p["ema21_15"][i15]
                        if e21 is not None:
                            invalid = (candle["c"] < e21 if direction == "long"
                                       else candle["c"] > e21)
                            if invalid:
                                signed = ((candle["c"] - pos["entry"]) / pos["risk"]
                                          if direction == "long" else
                                          (pos["entry"] - candle["c"]) / pos["risk"])
                                close_trade(pos, candle, ts, round(signed, 4),
                                            "early_exit")
                                closed = True
                                diag["early_exit"] += 1
                if not closed and pos["tp1_hit"]:
                    if direction == "long":
                        be_hit = candle["l"] <= pos["entry"]
                        tp2_hit = candle["h"] >= pos["tp2"]
                    else:
                        be_hit = candle["h"] >= pos["entry"]
                        tp2_hit = candle["l"] <= pos["tp2"]
                    if be_hit:  # SL-BE wins ties (conservative)
                        close_trade(pos, candle, ts, TP1_HALF, "tp1_sl_be")
                        closed = True
                    elif tp2_hit:
                        r2 = abs(pos["tp2"] - pos["entry"]) / pos["risk"]
                        close_trade(pos, candle, ts, round(TP1_HALF + 0.5 * r2, 4), "tp1_tp2")
                        closed = True
                    elif ts - pos["entry_ts"] > TIMEOUT_MS:
                        signed = ((candle["c"] - pos["entry"]) / pos["risk"]
                                  if direction == "long" else
                                  (pos["entry"] - candle["c"]) / pos["risk"])
                        close_trade(pos, candle, ts, round(TP1_HALF + 0.5 * signed, 4), "tp1_timeout")
                        closed = True
                    # v3 early exit for the remainder after TP1: instead of
                    # waiting for BE/TP2/timeout, exit at market on a 15M
                    # close back through EMA21(15M) against the trade.
                    if not closed and EARLY_EXIT_EMA21:
                        e21 = p["ema21_15"][i15]
                        if e21 is not None:
                            invalid = (candle["c"] < e21 if direction == "long"
                                       else candle["c"] > e21)
                            if invalid:
                                signed = ((candle["c"] - pos["entry"]) / pos["risk"]
                                          if direction == "long" else
                                          (pos["entry"] - candle["c"]) / pos["risk"])
                                close_trade(pos, candle, ts,
                                            round(TP1_HALF + 0.5 * signed, 4),
                                            "tp1_early_exit")
                                closed = True
                                diag["tp1_early_exit"] += 1
                if closed:
                    del positions[sym]
                continue  # 1 position per symbol: no new signal while open

            # --- new-signal evaluation
            if st["bias"] is None:
                diag["blocked_no_bias"] += 1
                continue
            if zone is None:
                diag["blocked_no_zone"] += 1
                continue
            direction = st["bias"]
            if zone["direction"] != direction:
                diag["blocked_zone_dir_mismatch"] += 1
                continue
            if zone["traded"]:
                diag["blocked_zone_traded"] += 1
                continue
            if zone["score"] < R.SCORE_MIN:
                diag["blocked_score_lt3"] += 1
                continue
            if not zone.get("touched"):
                touched = (candle["l"] <= zone["zone_hi"] if direction == "long"
                           else candle["h"] >= zone["zone_lo"])
                if touched:
                    zone["touched"] = True
                    diag["zone_touched"] += 1
                else:
                    diag["waiting_touch"] += 1
                    continue
            ch = p["ch"]
            if direction == "long":
                choch = (ch["last_lo"][i15] is not None and ch["prev_lo"][i15] is not None
                         and ch["last_lo"][i15] < ch["prev_lo"][i15]
                         and ch["last_hi"][i15] is not None
                         and candle["c"] > ch["last_hi"][i15])
            else:
                choch = (ch["last_hi"][i15] is not None and ch["prev_hi"][i15] is not None
                         and ch["last_hi"][i15] > ch["prev_hi"][i15]
                         and ch["last_lo"][i15] is not None
                         and candle["c"] < ch["last_lo"][i15])
            if not choch:
                diag["no_choch"] += 1
                continue
            diag["choch_pass"] += 1
            res = R.choch_and_reversal(p["c15"], p["sw_15"], i15, direction)
            if not res["passed"]:
                if res["reversal"] is None:
                    diag["choch_no_reversal"] += 1
                else:
                    diag["choch_no_volume"] += 1
                continue
            if len(positions) >= MAX_PARALLEL:
                diag["blocked_max_parallel"] += 1
                continue
            if kill:
                diag["blocked_killswitch"] += 1
                continue
            atr1h = p["atr_h1"][h1_i] if h1_i >= 0 else None
            if atr1h is None:
                diag["blocked_no_atr1h"] += 1
                continue
            if direction == "long":
                pb_low = min(c["l"] for c in p["h4"][zone["leg_hi_i"]:h4_i + 1])
            else:
                pb_low = max(c["h"] for c in p["h4"][zone["leg_lo_i"]:h4_i + 1])
            lv = R.compute_levels(zone, pb_low, candle["c"], atr1h, direction)
            if lv["risk"] <= 0:
                diag["blocked_bad_risk"] += 1
                continue
            zone["traded"] = True
            positions[sym] = {"symbol": sym, "direction": direction,
                              "entry_ts": ts, "entry": lv["entry"],
                              "sl": lv["sl"], "sl_orig": lv["sl"],
                              "tp1": lv["tp1"],
                              "tp2": lv["tp2"], "risk": lv["risk"],
                              "tp1_hit": False, "tp1_ts": None,
                              "score": zone["score"],
                              "score_detail": zone["score_detail"],
                              "zone_lo": zone["zone_lo"],
                              "zone_hi": zone["zone_hi"],
                              "leg_lo": zone["leg_lo"],
                              "leg_hi": zone["leg_hi"],
                              "pullback_low": pb_low,
                              "atr1h": atr1h}
            diag["signals"] += 1

    # positions still open at the end of the window are NOT counted as
    # closed trades (no exit price inside the window).
    open_left = len(positions)
    print(f"[backtest] done: {len(trades)} closed trades, "
          f"{open_left} positions still open at window end (excluded)")

    is_trades = [t for t in trades if t["period"] == "IS"]
    oos_trades = [t for t in trades if t["period"] == "OOS"]
    m_all, m_is, m_oos = metrics(trades), metrics(is_trades), metrics(oos_trades)
    per_symbol = {s: len([t for t in trades if t["symbol"] == s]) for s in SYMBOLS}
    per_symbol_is = {s: len([t for t in is_trades if t["symbol"] == s]) for s in SYMBOLS}
    per_symbol_oos = {s: len([t for t in oos_trades if t["symbol"] == s]) for s in SYMBOLS}
    reasons = dict(Counter(t["reason"] for t in trades))
    reasons_is = dict(Counter(t["reason"] for t in is_trades))
    reasons_oos = dict(Counter(t["reason"] for t in oos_trades))

    result = {
        "method": METHOD_LABEL,
        "v3_flags": {"early_exit_ema21": EARLY_EXIT_EMA21,
                     "full_exit_tp1": FULL_EXIT_TP1,
                     "leg_min_atr": R.LEG_MIN_ATR,
                     "score_min": R.SCORE_MIN,
                     "tp1_r": R.TP1_R,
                     "sl_atr_buffer": R.SL_ATR_BUFFER,
                     "vol_mult": R.VOL_MULT},
        "window": "2024-01-01..2025-10-31 (entries); warmup 2023 for indicators only",
        "source": "Binance UM klines, data.binance.vision (monthly zips)",
        "symbols": SYMBOLS,
        "risk_pct_per_trade": RISK_PCT,
        "max_parallel": MAX_PARALLEL,
        "timeout": "7 days (672 x 15M candles)",
        "missing_archives": missing_all,
        "open_positions_excluded_at_window_end": open_left,
        "diagnostics": dict(diag),
        "metrics_all": m_all,
        "metrics_IS_2024": m_is,
        "metrics_OOS_2025": m_oos,
        "fee_adjusted_all": {str(k): fee_adjusted(trades, k) for k in (0.0002, 0.0004)},
        "fee_adjusted_IS": {str(k): fee_adjusted(is_trades, k) for k in (0.0002, 0.0004)},
        "fee_adjusted_OOS": {str(k): fee_adjusted(oos_trades, k) for k in (0.0002, 0.0004)},
        "per_symbol_trades": per_symbol,
        "per_symbol_trades_IS": per_symbol_is,
        "per_symbol_trades_OOS": per_symbol_oos,
        "exit_reasons": reasons,
        "exit_reasons_IS": reasons_is,
        "exit_reasons_OOS": reasons_oos,
        "trades": trades,
    }
    with open(os.path.join(WORKDIR, "backtest_results.json"), "w") as f:
        json.dump(result, f, indent=1)
    print("[backtest] metrics ALL:", m_all)
    print("[backtest] metrics IS :", m_is)
    print("[backtest] metrics OOS:", m_oos)
    print("[backtest] exit reasons:", reasons)
    print("[backtest] per-symbol:", per_symbol)
    print("[backtest] diagnostics:", dict(diag))
    print("[backtest] results saved to backtest_results.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
