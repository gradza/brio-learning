#!/usr/bin/env python3
"""Kajian test MK #2 — grid backtest baru (Jan-Okt 2025, 15 simbol).

Grid A: filter MTF pada entry 15M (EMA filter dipertahankan vs diskala).
Grid B: entry 1H (EMA21 / EMA5 / EMA6) + filter 4H/1D.
Grid C: SL buffer (harga 0,25/0,3/0,5% dan ATR 0,1x/0,25x) x TP (i) menjauh / (ii) tetap.
Grid D: replay kronologis cap max-open 5/8/10 vs tanpa cap.

Setup umum = mtf_backtest.py / screened_backtest.py: screening harian
top-3 gainers (long) / bottom-3 losers (short) + quote volume 24j > $5M,
entry vol=mult 1.5x-prev + avoid=on, TP1 2R, timeout 48j (192 candle 15M),
exit di candle 15M, SL menang bila seri, satu posisi per simbol.
"""
import json
import math
import os
import statistics
import sys
from datetime import datetime, timezone

MK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mk-method")
sys.path.insert(0, os.path.abspath(MK))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mk_rules as R
import backtest as B
import screened_backtest as SB

WORKDIR = os.path.dirname(os.path.abspath(__file__))
MAX_HOLD = B.MAX_HOLD  # 192 candle 15M = 48 jam


# ---------------------------------------------------------------- helpers
def resample_4h(candles15):
    """Resample chronological 15m candles into 4h candles (16 x 15m)."""
    out = []
    for k in range(0, len(candles15) - 15, 16):
        grp = candles15[k:k + 16]
        if grp[0]["ts"] % 14400000 != 0:
            continue
        out.append({
            "ts": grp[0]["ts"], "o": grp[0]["o"], "h": max(x["h"] for x in grp),
            "l": min(x["l"] for x in grp), "c": grp[-1]["c"],
            "v": sum(x["v"] for x in grp),
        })
    return out


def resample_1d(candles15):
    """Resample chronological 15m candles into 1d candles (96 x 15m)."""
    out = []
    for k in range(0, len(candles15) - 95, 96):
        grp = candles15[k:k + 96]
        if grp[0]["ts"] % 86400000 != 0:
            continue
        out.append({
            "ts": grp[0]["ts"], "o": grp[0]["o"], "h": max(x["h"] for x in grp),
            "l": min(x["l"] for x in grp), "c": grp[-1]["c"],
            "v": sum(x["v"] for x in grp),
        })
    return out


def map_last_closed(base, base_period_ms, htf, htf_period_ms):
    """For each base candle, index of the last HTF candle whose close time
    (ts + htf_period_ms) is <= the base candle's close time
    (ts + base_period_ms). -1 when no HTF candle has closed yet."""
    out = []
    p = -1
    for c in base:
        end = c["ts"] + base_period_ms
        while p + 1 < len(htf) and htf[p + 1]["ts"] + htf_period_ms <= end:
            p += 1
        out.append(p)
    return out


def flag_ok(htf, ema_arr, idx, direction):
    """True/False if last fully-closed HTF candle close is on the trade side
    of its EMA; None when no HTF candle/EMA available yet."""
    if idx < 0 or idx >= len(htf) or ema_arr[idx] is None:
        return None
    c = htf[idx]["c"]
    return c > ema_arr[idx] if direction == "long" else c < ema_arr[idx]


def fee_adjusted(trades, fee_pct):
    adj = []
    for t in trades:
        rp = abs(t["entry"] - t["sl"]) / t["entry"] * 100.0
        adj.append(t["outcome_R"] - fee_pct / rp)
    return statistics.mean(adj) if adj else None


def se_avg(trades):
    if len(trades) < 2:
        return None, None
    vals = [t["outcome_R"] for t in trades]
    se = statistics.stdev(vals) / math.sqrt(len(vals))
    return round(se, 4), round(statistics.mean(vals) / se, 2) if se else None


def extra_stats(trades):
    rps = [abs(t["entry"] - t["sl"]) / t["entry"] * 100.0 for t in trades]
    holds = [(t["exit_ts"] - t["entry_ts"]) / 900000 for t in trades]
    return {
        "risk_pct_mean": round(statistics.mean(rps), 3) if rps else None,
        "risk_pct_median": round(statistics.median(rps), 3) if rps else None,
        "hold_candles_mean": round(statistics.mean(holds), 1) if holds else None,
        "hold_hours_mean": round(statistics.mean(holds) * 0.25, 1) if holds else None,
        "fee_002_avg_R": round(fee_adjusted(trades, 0.02), 3) if trades else None,
        "fee_004_avg_R": round(fee_adjusted(trades, 0.04), 3) if trades else None,
    }


def summarize(trades, events_n=None):
    m = B.metrics(trades)
    if "total_R" not in m:
        m["total_R"] = 0.0
    if "wins" not in m:
        m["wins"] = 0
    se, z = se_avg(trades)
    out = {**m, "se_avg_R": se, "z_vs_zero": z, **extra_stats(trades)}
    if events_n is not None:
        out["events"] = events_n
    return out


def simulate_events_custom(events, candles):
    """Mirror of B.simulate_events, except a TP hit is credited the ACTUAL
    signed move / risk instead of a hardcoded 2.0. Identical to
    B.simulate_events when TP1 is exactly 2R from entry (Grid A/B/D case);
    required for Grid C TP(ii), where TP stays at the OLD 2R level while
    risk is the NEW (wider) SL distance, so a TP win is worth
    2*risk_old/risk_new < 2R_new. B.simulate_events would over-credit it
    as a full 2.0R."""
    trades = []
    last_exit_idx = -1
    for ev in events:
        i = ev["i"]
        if i <= last_exit_idx:
            continue
        if i + MAX_HOLD >= len(candles):
            continue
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
                outcome = round(((tp1 - entry) / risk if direction == "long"
                                 else (entry - tp1) / risk), 4)
                reason = "tp1"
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


def simulate_all(events_by_sym, data):
    """Simulate a variant's events per symbol; return all trades."""
    all_trades = []
    for sym in B.SYMBOLS:
        all_trades.extend(B.simulate_events(events_by_sym[sym], data[sym]))
    return all_trades


def simulate_all_custom(events_by_sym, data):
    """Same as simulate_all but with the actual-move TP credit."""
    all_trades = []
    for sym in B.SYMBOLS:
        all_trades.extend(simulate_events_custom(events_by_sym[sym], data[sym]))
    return all_trades


def counterfactual(blocked_by_sym, data):
    """Simulate blocked events as if traded (one position per symbol inside
    the blocked subset). Returns summary + TP/SL counts."""
    tr = simulate_all(blocked_by_sym, data)
    tp = sum(1 for t in tr if t["reason"] == "tp1")
    sl = sum(1 for t in tr if t["reason"] == "sl")
    to = sum(1 for t in tr if t["reason"] == "timeout_48h")
    s = summarize(tr, events_n=sum(len(v) for v in blocked_by_sym.values()))
    s.update({"blocked_events": sum(len(v) for v in blocked_by_sym.values()),
              "cf_tp": tp, "cf_sl": sl, "cf_timeout": to})
    return s


def pct(sorted_vals, q):
    if not sorted_vals:
        return None
    idx = min(len(sorted_vals) - 1, max(0, int(round(q * (len(sorted_vals) - 1)))))
    return sorted_vals[idx]


# ---------------------------------------------------------------- exit logic (mirror of B.simulate_events)
def resolve_exit(ev, candles):
    """Resolve one event's exit on 15M candles. Returns
    (outcome_R, reason, exit_idx, exit_price)."""
    i = ev["i"]
    entry, sl, tp1, risk = ev["entry"], ev["sl"], ev["tp1"], ev["risk"]
    direction = ev["direction"]
    for j in range(i + 1, i + MAX_HOLD + 1):
        c = candles[j]
        if direction == "long":
            sl_hit = c["l"] <= sl
            tp_hit = c["h"] >= tp1
        else:
            sl_hit = c["h"] >= sl
            tp_hit = c["l"] <= tp1
        if sl_hit and tp_hit:
            return -1.0, "sl", j, sl
        if sl_hit:
            return -1.0, "sl", j, sl
        if tp_hit:
            return 2.0, "tp1", j, tp1
    c = candles[i + MAX_HOLD]
    signed = ((c["c"] - entry) / risk if direction == "long"
              else (entry - c["c"]) / risk)
    return round(signed, 4), "timeout_48h", i + MAX_HOLD, c["c"]


def replay_cap(all_events, data, cap):
    """Chronological replay with a max-open cap (per variant portfolio).
    all_events: flat list of event dicts (any symbols). cap=None = no cap.
    Returns (trades, blocked_events)."""
    evs = sorted(all_events, key=lambda e: (e["i"], e["symbol"]))
    open_trades = []  # dicts with symbol + exit_idx
    trades, blocked = [], []
    for ev in evs:
        i = ev["i"]
        candles = data[ev["symbol"]]
        if i + MAX_HOLD >= len(candles):
            continue  # not enough candles left to resolve
        open_trades = [t for t in open_trades if t["exit_idx"] > i]
        if any(t["symbol"] == ev["symbol"] for t in open_trades):
            continue  # symbol still has an open position (not a cap block)
        if cap is not None and len(open_trades) >= cap:
            blocked.append(ev)
            continue
        outcome, reason, exit_idx, exit_price = resolve_exit(ev, candles)
        tr = {"symbol": ev["symbol"], "direction": ev["direction"],
              "entry_ts": candles[i]["ts"], "entry": ev["entry"],
              "sl": ev["sl"], "tp1": ev["tp1"], "risk": ev["risk"],
              "exit_ts": candles[exit_idx]["ts"], "exit_price": exit_price,
              "outcome_R": outcome, "reason": reason, "exit_idx": exit_idx}
        trades.append(tr)
        open_trades.append(tr)
    return trades, blocked


def open_distribution(trades):
    """Concurrent-open-position distribution sampled at entry/exit events."""
    pts = []
    for t in trades:
        pts.append((t["entry_ts"], 1))
        pts.append((t["exit_ts"], -1))
    pts.sort(key=lambda x: (x[0], x[1]))  # exits (-1) before entries (+1) at same ts
    cur, counts = 0, []
    for _, d in pts:
        cur += d
        counts.append(cur)
    counts.sort()
    return {"max": max(counts) if counts else 0,
            "median": round(statistics.median(counts), 1) if counts else None,
            "p90": pct(counts, 0.90), "p95": pct(counts, 0.95)}


# ---------------------------------------------------------------- paired analysis (Grid C)
def outcome_class(t):
    return "TP" if t["reason"] == "tp1" else ("SL" if t["reason"] == "sl" else "timeout")


def paired_analysis(base_trades, buf_trades):
    def key(t):
        return (t["symbol"], t["entry_ts"], t["direction"])
    bm = {key(t): t for t in base_trades}
    um = {key(t): t for t in buf_trades}
    common = set(bm) & set(um)
    mat = {}
    diffs = []
    for k in common:
        bc, uc = outcome_class(bm[k]), outcome_class(um[k])
        mat[f"{bc}->{uc}"] = mat.get(f"{bc}->{uc}", 0) + 1
        diffs.append(um[k]["outcome_R"] - bm[k]["outcome_R"])
    return {
        "paired_n": len(common),
        "base_only_trades": len(bm) - len(common),
        "buffered_only_trades": len(um) - len(common),
        "transition_matrix": mat,
        "SL_to_TP_saved": mat.get("SL->TP", 0),
        "TP_to_SL_lost": mat.get("TP->SL", 0),
        "SL_to_SL": mat.get("SL->SL", 0),
        "TP_to_TP": mat.get("TP->TP", 0),
        "paired_mean_diff_R": round(statistics.mean(diffs), 4) if diffs else None,
        "paired_improved": sum(1 for d in diffs if d > 0),
        "paired_worsened": sum(1 for d in diffs if d < 0),
        "paired_unchanged": sum(1 for d in diffs if d == 0),
    }


def buffered_events(events, mode, value, tp_mode):
    """Apply an SL buffer to a list of events. mode 'pct' (value = fraction)
    or 'atr' (value = ATR multiple). tp_mode 'i' = TP menjauh (2R baru),
    'ii' = TP tetap di level lama (2R lama). Returns (events, n_skipped)."""
    out, skipped = [], 0
    for ev in events:
        entry, sl0, risk0 = ev["entry"], ev["sl"], ev["risk"]
        if mode == "pct":
            sl = sl0 * (1 - value) if ev["direction"] == "long" else sl0 * (1 + value)
        else:
            a = ev.get("atr")
            if a is None:
                skipped += 1
                continue
            sl = sl0 - value * a if ev["direction"] == "long" else sl0 + value * a
        risk = abs(entry - sl)
        if risk <= 0:
            skipped += 1
            continue
        if tp_mode == "i":
            tp = entry + 2 * risk if ev["direction"] == "long" else entry - 2 * risk
        else:
            tp = entry + 2 * risk0 if ev["direction"] == "long" else entry - 2 * risk0
        out.append({**ev, "sl": sl, "tp1": tp, "risk": risk})
    return out, skipped


# ---------------------------------------------------------------- main
def main():
    print("[kajian-test2] loading klines with quote volume...")
    data, stats = {}, {}
    for sym in B.SYMBOLS:
        data[sym] = SB.load_symbol_qv(sym)
        stats[sym] = SB.daily_stats(data[sym])
    dates = sorted({d for s in stats.values() for d in s})
    n_days = len(dates)
    print(f"[kajian-test2] {n_days} days ({dates[0]}..{dates[-1]}), "
          f"{len(B.SYMBOLS)} symbols")

    # daily allowed directions (identical to screened_backtest.py / mtf_backtest.py)
    allowed = {}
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

    # ------------------------------------------------ 15M events + MTF flags
    print("[kajian-test2] building 15M events + MTF flags...")
    events15 = {}  # sym -> list of events (BASE screened, with flags + atr)
    for sym in B.SYMBOLS:
        candles = data[sym]
        closes = [c["c"] for c in candles]
        ema21 = R.ema(closes)
        atr14 = R.atr(candles)
        h1 = R.resample_1h(candles)
        h1e50 = R.ema([c["c"] for c in h1], 50)
        h1e12 = R.ema([c["c"] for c in h1], 12)
        h1e13 = R.ema([c["c"] for c in h1], 13)
        h4 = resample_4h(candles)
        h4e50 = R.ema([c["c"] for c in h4], 50)
        h4e12 = R.ema([c["c"] for c in h4], 12)
        h4e13 = R.ema([c["c"] for c in h4], 13)
        d1 = resample_1d(candles)
        d1e50 = R.ema([c["c"] for c in d1], 50)
        d1e8 = R.ema([c["c"] for c in d1], 8)
        map1h = map_last_closed(candles, 900000, h1, 3600000)
        map4h = map_last_closed(candles, 900000, h4, 14400000)
        map1d = map_last_closed(candles, 900000, d1, 86400000)
        ev_list = []
        for i in range(21, len(candles)):
            d = datetime.fromtimestamp(candles[i]["ts"] / 1000,
                                       timezone.utc).date().isoformat()
            for direction in ("long", "short"):
                if not allowed[(sym, d)][direction]:
                    continue
                ev = R.evaluate(candles, i, direction, ema21, atr14,
                                vol_mode="mult", avoid_on=True)
                if not ev["passed"]:
                    continue
                lv = R.compute_levels(candles, i, direction, ema21)
                ev_list.append({
                    "symbol": sym, "i": i, "direction": direction,
                    "entry": lv["entry"], "sl": lv["sl"], "tp1": lv["tp1"],
                    "risk": lv["risk"], "atr": atr14[i],
                    "f1h50": flag_ok(h1, h1e50, map1h[i], direction),
                    "f4h50": flag_ok(h4, h4e50, map4h[i], direction),
                    "f4h12": flag_ok(h4, h4e12, map4h[i], direction),
                    "f4h13": flag_ok(h4, h4e13, map4h[i], direction),
                    "f1d50": flag_ok(d1, d1e50, map1d[i], direction),
                    "f1d8": flag_ok(d1, d1e8, map1d[i], direction),
                })
        events15[sym] = ev_list
        print(f"  {sym}: {len(ev_list)} screened 15M events "
              f"({len(h1)} 1h, {len(h4)} 4h, {len(d1)} 1d candles)")
    n_ev15 = sum(len(v) for v in events15.values())
    print(f"[kajian-test2] total 15M screened events: {n_ev15}")

    # ------------------------------------------------ 1H events (Grid B)
    print("[kajian-test2] building 1H events...")
    events1h = {}  # sym -> {ema_name: [events]}
    for sym in B.SYMBOLS:
        candles = data[sym]
        ts15_index = {c["ts"]: idx for idx, c in enumerate(candles)}
        h1 = R.resample_1h(candles)
        closes1h = [c["c"] for c in h1]
        ema21_1h = R.ema(closes1h, 21)
        ema5_1h = R.ema(closes1h, 5)
        ema6_1h = R.ema(closes1h, 6)
        atr14_1h = R.atr(h1)
        h4 = resample_4h(candles)
        h4e50 = R.ema([c["c"] for c in h4], 50)
        h4e12 = R.ema([c["c"] for c in h4], 12)
        d1 = resample_1d(candles)
        d1e50 = R.ema([c["c"] for c in d1], 50)
        d1e8 = R.ema([c["c"] for c in d1], 8)
        map4h = map_last_closed(h1, 3600000, h4, 14400000)
        map1d = map_last_closed(h1, 3600000, d1, 86400000)
        per_ema = {"ema21": [], "ema5": [], "ema6": []}
        emas = {"ema21": ema21_1h, "ema5": ema5_1h, "ema6": ema6_1h}
        for k in range(21, len(h1)):
            d = datetime.fromtimestamp(h1[k]["ts"] / 1000,
                                       timezone.utc).date().isoformat()
            i15 = ts15_index[h1[k]["ts"] + 2700000]
            for direction in ("long", "short"):
                if not allowed[(sym, d)][direction]:
                    continue
                flags = {
                    "f4h50": flag_ok(h4, h4e50, map4h[k], direction),
                    "f4h12": flag_ok(h4, h4e12, map4h[k], direction),
                    "f1d50": flag_ok(d1, d1e50, map1d[k], direction),
                    "f1d8": flag_ok(d1, d1e8, map1d[k], direction),
                }
                for ema_name, ema_arr in emas.items():
                    ev = R.evaluate(h1, k, direction, ema_arr, atr14_1h,
                                    vol_mode="mult", avoid_on=True)
                    if not ev["passed"]:
                        continue
                    lv = R.compute_levels(h1, k, direction, ema_arr)
                    per_ema[ema_name].append({
                        "symbol": sym, "i": i15, "direction": direction,
                        "entry": lv["entry"], "sl": lv["sl"], "tp1": lv["tp1"],
                        "risk": lv["risk"], "atr": atr14_1h[k],
                        "k_1h": k, **flags})
        events1h[sym] = per_ema
        print(f"  {sym}: 1H events ema21={len(per_ema['ema21'])} "
              f"ema5={len(per_ema['ema5'])} ema6={len(per_ema['ema6'])}")

    results = {"window": "2025-01-01..2025-10-31", "days": n_days,
               "symbols": B.SYMBOLS,
               "setup": "screening top-3/bottom-3 + qv>$5M; entry vol=mult "
                        "avoid=on; TP1 2R; timeout 48h (192x15M); SL wins ties; "
                        "one position per symbol",
               "grid_A": {}, "grid_B": {}, "grid_C": {}, "grid_D": {}}

    # ================================================= GRID A
    print("[kajian-test2] GRID A — MTF filters on 15M entry...")
    variants_A = {
        "A0_BASE": lambda e: True,
        "A1_MTF-1H-EMA50": lambda e: e["f1h50"] is True,
        "A2_MTF-4H-EMA50": lambda e: e["f4h50"] is True,
        "A3_MTF-4H-EMA12": lambda e: e["f4h12"] is True,
        "A4_MTF-4H-EMA13": lambda e: e["f4h13"] is True,
        "A5_1H-EMA50_AND_4H-EMA50": lambda e: e["f1h50"] is True and e["f4h50"] is True,
        "A6_1H-EMA50_AND_4H-EMA12": lambda e: e["f1h50"] is True and e["f4h12"] is True,
        "A7_1H-EMA50_AND_4H-EMA13": lambda e: e["f1h50"] is True and e["f4h13"] is True,
        "A8_4H-EMA50_AND_1D-EMA50": lambda e: e["f4h50"] is True and e["f1d50"] is True,
        "A9_4H-EMA12_AND_1D-EMA8": lambda e: e["f4h12"] is True and e["f1d8"] is True,
    }
    trades_A = {}
    for name, filt in variants_A.items():
        evs = {s: [e for e in events15[s] if filt(e)] for s in B.SYMBOLS}
        tr = simulate_all(evs, data)
        trades_A[name] = tr
        n_ev = sum(len(v) for v in evs.values())
        res = summarize(tr, events_n=n_ev)
        res["blocked_events"] = n_ev15 - n_ev
        if name != "A0_BASE":
            blocked = {s: [e for e in events15[s] if not filt(e)] for s in B.SYMBOLS}
            res["blocked_counterfactual"] = counterfactual(blocked, data)
        results["grid_A"][name] = res
        print(f"  {name}: {n_ev} events, {res['trades']} trades, win "
              f"{res['win_rate']}%, avg {res['avg_R']}R (SE {res['se_avg_R']}, "
              f"z {res['z_vs_zero']}), PF {res['profit_factor']}, "
              f"MDD {res['max_drawdown_R']}R, total {res['total_R']}R, "
              f"blocked {res['blocked_events']}")

    # consistency checks vs mtf_backtest.py reference numbers
    checks = {
        "A0_BASE": {"trades": 3845, "avg_R": 0.162},
        "A1_MTF-1H-EMA50": {"trades": 2424, "avg_R": 0.177},
        "A2_MTF-4H-EMA50": {"trades": 2063, "avg_R": 0.159},
    }
    results["consistency_checks"] = {}
    for name, exp in checks.items():
        got = results["grid_A"][name]
        ok = (got["trades"] == exp["trades"]
              and abs(got["avg_R"] - exp["avg_R"]) < 0.0015)
        results["consistency_checks"][name] = {
            "expected": exp,
            "got": {"trades": got["trades"], "avg_R": got["avg_R"]},
            "match": ok}
        print(f"  [check] {name}: expected {exp['trades']} trades / "
              f"{exp['avg_R']}R, got {got['trades']} / {got['avg_R']}R "
              f"-> {'MATCH' if ok else 'MISMATCH'}")

    # ================================================= GRID B
    print("[kajian-test2] GRID B — 1H entry...")
    variants_B = {
        "B1_EMA21_no-filter": ("ema21", lambda e: True),
        "B2_EMA21_4H-EMA50": ("ema21", lambda e: e["f4h50"] is True),
        "B3_EMA21_4H-EMA12": ("ema21", lambda e: e["f4h12"] is True),
        "B4_EMA21_4H-EMA12_AND_1D-EMA8": ("ema21", lambda e: e["f4h12"] is True and e["f1d8"] is True),
        "B5_EMA21_4H-EMA50_AND_1D-EMA50": ("ema21", lambda e: e["f4h50"] is True and e["f1d50"] is True),
        "B6_EMA5_no-filter": ("ema5", lambda e: True),
        "B7_EMA5_4H-EMA12": ("ema5", lambda e: e["f4h12"] is True),
        "B8_EMA5_4H-EMA12_AND_1D-EMA8": ("ema5", lambda e: e["f4h12"] is True and e["f1d8"] is True),
        "B9_EMA6_no-filter": ("ema6", lambda e: True),
        "B10_EMA6_4H-EMA12": ("ema6", lambda e: e["f4h12"] is True),
    }
    for name, (ema_name, filt) in variants_B.items():
        evs = {s: [e for e in events1h[s][ema_name] if filt(e)] for s in B.SYMBOLS}
        tr = simulate_all(evs, data)
        n_ev = sum(len(v) for v in evs.values())
        res = summarize(tr, events_n=n_ev)
        res["events_per_day"] = round(n_ev / n_days, 2)
        res["trades_per_day"] = round(res["trades"] / n_days, 2)
        results["grid_B"][name] = res
        print(f"  {name}: {n_ev} events ({res['events_per_day']}/hari), "
              f"{res['trades']} trades ({res['trades_per_day']}/hari), win "
              f"{res['win_rate']}%, avg {res['avg_R']}R (SE {res['se_avg_R']}, "
              f"z {res['z_vs_zero']}), PF {res['profit_factor']}, "
              f"MDD {res['max_drawdown_R']}R, total {res['total_R']}R, "
              f"hold {res['hold_hours_mean']}h")

    # ================================================= GRID C
    print("[kajian-test2] GRID C — SL buffer on 15M BASE events...")
    # Paired references simulated with the SAME custom simulator (identical
    # to B.simulate_events for no-buffer events, TP1 = 2R by construction).
    base_trades_c = simulate_all_custom(events15, data)
    assert len(base_trades_c) == len(trades_A["A0_BASE"]) and \
        abs(sum(t["outcome_R"] for t in base_trades_c)
            - sum(t["outcome_R"] for t in trades_A["A0_BASE"])) < 1e-6, \
        "custom simulator diverges from B.simulate_events on no-buffer events"
    print("  [check] custom simulator == B.simulate_events on BASE "
          f"({len(base_trades_c)} trades)")
    a1_events = {s: [e for e in events15[s] if e["f1h50"] is True] for s in B.SYMBOLS}
    a1_trades_c = simulate_all_custom(a1_events, data)
    candidates = [
        ("pct_0.25pct", "pct", 0.0025), ("pct_0.3pct", "pct", 0.003),
        ("pct_0.5pct", "pct", 0.005),
        ("atr_0.1x", "atr", 0.1), ("atr_0.25x", "atr", 0.25),
    ]
    grid_c = {"base_events": n_ev15, "note": "paired vs no-buffer on identical "
              "event lists; TP(i)=TP menjauh 2R baru, TP(ii)=TP tetap 2R lama"}
    for cname, mode, value in candidates:
        for tp_mode in ("i", "ii"):
            key = f"C_{cname}_TP{tp_mode}"
            bev, skipped = buffered_events(
                [e for s in B.SYMBOLS for e in events15[s]], mode, value, tp_mode)
            bev_by_sym = {s: [e for e in bev if e["symbol"] == s] for s in B.SYMBOLS}
            tr = simulate_all_custom(bev_by_sym, data)
            res = summarize(tr, events_n=len(bev))
            res["skipped_events"] = skipped
            res["paired_vs_no_buffer"] = paired_analysis(base_trades_c, tr)
            grid_c[key] = res
            print(f"  {key}: {len(bev)} events, {res['trades']} trades, win "
                  f"{res['win_rate']}%, avg {res['avg_R']}R (SE {res['se_avg_R']}), "
                  f"PF {res['profit_factor']}, MDD {res['max_drawdown_R']}R, "
                  f"total {res['total_R']}R, SL->TP {res['paired_vs_no_buffer']['SL_to_TP_saved']}, "
                  f"TP->SL {res['paired_vs_no_buffer']['TP_to_SL_lost']}")
    # buffer on the A1 (MTF-1H-EMA50) subset, 0.25% and 0.5% only
    for cname, mode, value in [("pct_0.25pct", "pct", 0.0025),
                               ("pct_0.5pct", "pct", 0.005)]:
        for tp_mode in ("i", "ii"):
            key = f"C_A1_{cname}_TP{tp_mode}"
            bev, skipped = buffered_events(
                [e for s in B.SYMBOLS for e in a1_events[s]], mode, value, tp_mode)
            bev_by_sym = {s: [e for e in bev if e["symbol"] == s] for s in B.SYMBOLS}
            tr = simulate_all_custom(bev_by_sym, data)
            res = summarize(tr, events_n=len(bev))
            res["skipped_events"] = skipped
            res["paired_vs_no_buffer"] = paired_analysis(a1_trades_c, tr)
            grid_c[key] = res
            print(f"  {key}: {len(bev)} events, {res['trades']} trades, win "
                  f"{res['win_rate']}%, avg {res['avg_R']}R (SE {res['se_avg_R']}), "
                  f"PF {res['profit_factor']}, MDD {res['max_drawdown_R']}R, "
                  f"total {res['total_R']}R, SL->TP {res['paired_vs_no_buffer']['SL_to_TP_saved']}, "
                  f"TP->SL {res['paired_vs_no_buffer']['TP_to_SL_lost']}")
    results["grid_C"] = grid_c

    # ================================================= GRID D
    print("[kajian-test2] GRID D — cap max-open replay...")
    grid_d = {}
    for vname, evs_by_sym in (("BASE", events15),
                              ("MTF-1H-EMA50", {s: [e for e in events15[s] if e["f1h50"] is True]
                                                for s in B.SYMBOLS})):
        flat = [e for s in B.SYMBOLS for e in evs_by_sym[s]]
        for cap in (None, 5, 8, 10):
            tr, blocked = replay_cap(flat, data, cap)
            res = summarize(tr, events_n=len(flat))
            res["cap"] = cap
            res["blocked_max_open"] = len(blocked)
            if cap is not None:
                blk_by_sym = {s: [e for e in blocked if e["symbol"] == s] for s in B.SYMBOLS}
                res["blocked_counterfactual"] = counterfactual(blk_by_sym, data)
            else:
                res["open_distribution"] = open_distribution(tr)
                res["note"] = "no-cap replay must match simulate_events (Grid A)"
            grid_d[f"D_{vname}_cap{cap if cap is not None else 'none'}"] = res
            print(f"  D {vname} cap={cap}: {res['trades']} trades, win "
                  f"{res['win_rate']}%, avg {res['avg_R']}R, "
                  f"total {res['total_R']}R, blocked {res['blocked_max_open']}")
    results["grid_D"] = grid_d

    out_path = os.path.join(WORKDIR, "kajian_test2_results.json")
    with open(out_path, "w") as f:
        json.dump(results, f, indent=1)
    print(f"[kajian-test2] results saved to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
