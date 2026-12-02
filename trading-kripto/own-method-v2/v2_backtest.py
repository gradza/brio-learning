#!/usr/bin/env python3
"""Backtest own-method v2 — exit modules R/S + Fibonacci as comparators of v1.1.

Entry / screening / SL / sizing are IDENTICAL to own-method v1.1
(METHOD-PLAN.md v1 §7: score >= 4, TP1 1.5R, SL = zone - 0.25xATR(14) 1H,
TP2 = Fib ext 161.8%, breakeven after TP1, timeout 7 days). Only the exit
module changes. Comparison is apple-to-apple: the 69 v1.1 control entries
are re-simulated under each exit variant (METHOD-PLAN v2 §0: "trade entry
yang SAMA — hanya exit yang disimulasikan ulang").

Step 0 (mandatory verification): the control run reproduces v1.1 by
calling the ORIGINAL backtest.main() with the CURRENT own_rules.py
(SCORE_MIN=4, TP1_R=1.5 — the same code path grid_runner used to produce
backtest_results_v1.1.json). Entry list + IS/OOS metrics are compared
against the saved v1.1 file; the run aborts if they do not match
(tolerance 0.005R).

Variants (METHOD-PLAN v2 §1; R = |entry - SL|):
  A   TP at nearest R/S level (first H4 fractal-5 swing high above entry
      for long / swing low below entry for short; swings confirmed as of
      entry, i.e. index <= last-closed-H4 - 2). Skip trade if R/S < 0.5R.
  B   Split 50/50: first half at whichever comes first, TP1 (1.5R) or R/S;
      second half at the other one. SL -> breakeven after first half.
      (Note: METHOD-PLAN v2 §1 writes "TP1 v1 (2R)" — that is a leftover
      from v1.0; v1.1 TP1 is 1.5R, and the task spec confirms 1.5R.)
  C1  TP1 = Fib ext 127.2% of H4 leg (50%), TP2 = Fib ext 161.8% (50%).
  C2  TP1 = Fib ext 161.8% (50%), TP2 = Fib ext 261.8% (50%).
  D1  TP1 = 1.5R (50%); remainder exits on 15M close retracing to Fib 0.5
      of entry -> running extreme since entry, or TP2 Fib 161.8% if hit
      first, or SL-breakeven. Timeout 7 days.
  D2  Same as D1 with retrace Fib 0.618.
Diagnostics (NOT §1 variants, NOT eligible for selection as v2):
  A-alt / B-alt: same as A/B but R/S = MOST RECENT confirmed H4 swing
      above/below entry (instead of nearest by price). Included because
      the literal nearest-by-price level is usually a trivial fractal
      within 0.5R of entry (see report); the diagnostic shows whether
      the R/S-exit idea has merit under a more sensible level definition.

Conventions (same as v1 backtest): SL wins same-candle ties
(conservative); after TP1, SL-BE wins ties vs TP2; timeout 7 days;
exit_price recorded as candle close (v1 convention) with exit_level
recorded separately; positions still open when 15M data ends are
excluded from that variant and counted (v1 excluded 0 — all 69 control
trades closed inside the window).

Data: genuine Binance USDT-perp klines from data.binance.vision
(monthly zips in ../own-method/data/klines/), Jan 2024-Oct 2025,
15 symbols, walk-forward IS 2024 / OOS 2025. No API keys, no trading.
Stdlib only.
"""
import argparse
import bisect
import json
import os
import statistics
import sys
from collections import Counter
from datetime import datetime, timezone

WORKDIR = os.path.dirname(os.path.abspath(__file__))
V1DIR = os.path.normpath(os.path.join(WORKDIR, "..", "own-method"))
V1_RESULTS = os.path.join(V1DIR, "backtest_results_v1.1.json")
CONTROL_FILE = os.path.join(WORKDIR, "control_v11_repro.json")
OUT_FILE = os.path.join(WORKDIR, "v2_backtest_results.json")

sys.path.insert(0, V1DIR)
import own_rules as R
import backtest as B

MS_4H = 4 * 3600000
TIMEOUT_MS = 672 * 900000  # 7 days of 15M candles
IS_END_MS = int(datetime(2025, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
RS_MIN_R = 0.5
FIB_C1 = (1.272, 1.618)
FIB_C2 = (1.618, 2.618)


# ---------------------------------------------------------------- control run
def run_control():
    """Reproduce v1.1 with the original code path (grid_runner pattern:
    point B.WORKDIR at this dir, call B.main())."""
    print("[v2] CONTROL: reproducing v1.1 via original backtest.main() ...",
          flush=True)
    B.WORKDIR = WORKDIR
    B.main()
    os.rename(os.path.join(WORKDIR, "backtest_results.json"), CONTROL_FILE)
    print("[v2] control results saved to control_v11_repro.json", flush=True)
    return json.load(open(CONTROL_FILE))


def verify_control(control):
    """Compare control run against saved v1.1 results. Returns a report
    dict; aborts (SystemExit) on mismatch."""
    saved = json.load(open(V1_RESULTS))
    rep = {"saved_file": "backtest_results_v1.1.json",
           "control_file": "control_v11_repro.json"}
    ct, st = control["trades"], saved["trades"]
    rep["trades_control"] = len(ct)
    rep["trades_saved"] = len(st)
    rep["entry_ts_match"] = (
        [t["entry_ts"] for t in ct] == [t["entry_ts"] for t in st])
    rep["symbols_match"] = (
        [t["symbol"] for t in ct] == [t["symbol"] for t in st])
    diffs = [abs(a["outcome_R"] - b["outcome_R"])
             for a, b in zip(ct, st)]
    rep["max_abs_outcome_diff_R"] = round(max(diffs), 6) if diffs else None
    for key in ("metrics_all", "metrics_IS_2024", "metrics_OOS_2025"):
        for m in ("avg_R", "profit_factor", "trades", "win_rate",
                  "max_drawdown_R", "total_R"):
            rep[f"{key}.{m}.control"] = control[key][m]
            rep[f"{key}.{m}.saved"] = saved[key][m]
    ok = (rep["entry_ts_match"] and rep["symbols_match"]
          and len(ct) == len(st) == 69
          and (max(diffs) if diffs else 1) <= 0.005
          and abs(control["metrics_IS_2024"]["avg_R"]
                  - saved["metrics_IS_2024"]["avg_R"]) <= 0.005
          and abs(control["metrics_OOS_2025"]["avg_R"]
                  - saved["metrics_OOS_2025"]["avg_R"]) <= 0.005)
    rep["reproduction_ok"] = bool(ok)
    print("[v2] VERIFICATION:", json.dumps(rep, indent=1), flush=True)
    if not ok:
        print("[v2] FATAL: control run does NOT reproduce v1.1 — aborting "
              "before any variant simulation.", flush=True)
        raise SystemExit(2)
    return rep


# ---------------------------------------------------------------- data
def load_variant_data():
    """15M + 4H klines and H4 fractal swings per symbol (same loader and
    same archives as the v1 backtest)."""
    data = {}
    for sym in B.SYMBOLS:
        c15, miss1 = B.load_series(sym, "15m")
        h4, miss2 = B.load_series(sym, "4h")
        data[sym] = {
            "c15": c15, "ts15": [c["ts"] for c in c15],
            "h4": h4, "closes4h": [c["ts"] + MS_4H for c in h4],
            "sw_h4": R.swing_fractals(h4),
        }
        print(f"  {sym}: 15m={len(c15)} 4h={len(h4)} "
              f"swings_h4={len(data[sym]['sw_h4'])}", flush=True)
    return data


# ---------------------------------------------------------------- helpers
def sgn(price, t):
    """Signed R-multiple of `price` relative to trade t."""
    return ((price - t["entry"]) / t["risk"] if t["direction"] == "long"
            else (t["entry"] - price) / t["risk"])


def sl_hit(c, t):
    return (c["l"] <= t["sl"] if t["direction"] == "long"
            else c["h"] >= t["sl"])


def level_hit(c, level, t):
    """Price level touched within candle c (limit-order semantics)."""
    return (c["h"] >= level if t["direction"] == "long"
            else c["l"] <= level)


def be_hit(c, t):
    """Remaining position's breakeven stop touched."""
    return (c["l"] <= t["entry"] if t["direction"] == "long"
            else c["h"] >= t["entry"])


def candles_after(data, sym, entry_ts):
    d = data[sym]
    j = bisect.bisect_right(d["ts15"], entry_ts)
    return d["c15"][j:]


def base_record(t):
    return {"symbol": t["symbol"], "direction": t["direction"],
            "entry_ts": t["entry_ts"], "entry": t["entry"],
            "sl": t["sl"], "risk": t["risk"],
            "tp1_v11": t["tp1"], "tp2_v11": t["tp2"],
            "leg_lo": t["leg_lo"], "leg_hi": t["leg_hi"],
            "pullback_low": t["pullback_low"], "score": t["score"],
            "period": t["period"]}


def finish(rec, t, candle, outcome, reason, exit_level=None):
    rec.update({"exit_ts": candle["ts"], "exit_price": candle["c"],
                "exit_level": exit_level,
                "outcome_R": round(outcome, 4), "reason": reason,
                "hold_hours": round((candle["ts"] - t["entry_ts"]) / 3600000, 2)})
    return rec


def fib_levels(t, ext1, ext2):
    """Fib extension targets from the H4 leg, measured from the pullback
    extreme (same construction as v1 TP2). Returns (tp1, tp2)."""
    leg = t["leg_hi"] - t["leg_lo"]
    pb = t["pullback_low"]
    if t["direction"] == "long":
        return pb + ext1 * leg, pb + ext2 * leg
    return pb - ext1 * leg, pb - ext2 * leg


def rs_level(data, sym, entry_ts, direction, entry, mode="nearest"):
    """R/S level at entry: confirmed H4 fractal-5 swing high above entry
    (long) / swing low below entry (short). Confirmation = swing index
    <= last-closed-H4-index - 2 (no lookahead). mode 'nearest' = closest
    in price; mode 'recent' = most recently formed (diagnostic only)."""
    d = data[sym]
    h4_i = bisect.bisect_right(d["closes4h"], entry_ts) - 1
    if h4_i < 2:
        return None
    if direction == "long":
        cands = [s for s in d["sw_h4"] if s["kind"] == "high"
                 and s["i"] <= h4_i - 2 and s["price"] > entry]
        if not cands:
            return None
        if mode == "recent":
            return max(cands, key=lambda s: s["i"])["price"]
        return min(s["price"] for s in cands)
    cands = [s for s in d["sw_h4"] if s["kind"] == "low"
             and s["i"] <= h4_i - 2 and s["price"] < entry]
    if not cands:
        return None
    if mode == "recent":
        return max(cands, key=lambda s: s["i"])["price"]
    return max(s["price"] for s in cands)

# ---------------------------------------------------------------- simulators
# Each returns (trade_record_or_None, skip_reason_or_None).
# skip_reason is set when the trade is not taken / not closed inside data.

def sim_A(t, data):
    """A — full exit at nearest R/S level; skip if R/S < 0.5R."""
    rec = base_record(t)
    rs = rs_level(data, t["symbol"], t["entry_ts"], t["direction"],
                  t["entry"], mode="nearest")
    rec["rs_level"] = rs
    if rs is None:
        return None, "no_rs_level"
    rec["rs_dist_R"] = round(abs(rs - t["entry"]) / t["risk"], 3)
    if rec["rs_dist_R"] < RS_MIN_R:
        return None, "rs_too_close"
    for c in candles_after(data, t["symbol"], t["entry_ts"]):
        if sl_hit(c, t):  # SL wins ties (conservative)
            return finish(rec, t, c, -1.0, "a_sl", exit_level=t["sl"]), None
        if level_hit(c, rs, t):
            return finish(rec, t, c, sgn(rs, t), "a_rs_tp",
                          exit_level=rs), None
        if c["ts"] - t["entry_ts"] > TIMEOUT_MS:
            return finish(rec, t, c, sgn(c["c"], t), "a_timeout"), None
    return None, "open_at_data_end"


def sim_B(t, data, rs_mode="nearest"):
    """B — split 50/50: first half at whichever of TP1 (1.5R) / R/S comes
    first; second half at the other one; SL -> breakeven after the first
    half. Same-candle order (conservative): SL-BE before the second target.
    No skip rule for B (the task scopes the <0.5R skip to A only)."""
    tag = "b" if rs_mode == "nearest" else "b_alt"
    rec = base_record(t)
    rs = rs_level(data, t["symbol"], t["entry_ts"], t["direction"],
                  t["entry"], mode=rs_mode)
    rec["rs_level"] = rs
    if rs is None:
        return None, "no_rs_level"
    rec["rs_dist_R"] = round(abs(rs - t["entry"]) / t["risk"], 3)
    tp1 = t["tp1"]
    near, far = (tp1, rs) if abs(tp1 - t["entry"]) <= abs(rs - t["entry"]) \
        else (rs, tp1)
    near_is_tp1 = (near == tp1)
    rec["first_target"] = near
    rec["second_target"] = far

    def second_half(c, first_r, first_name):
        """Remainder after the first half exited. Returns a finished
        record, or None to keep waiting (caller continues the loop)."""
        if be_hit(c, t):
            return finish(rec, t, c, first_r, f"{tag}_first_be"), True
        if level_hit(c, far, t):
            return finish(rec, t, c, first_r + 0.5 * sgn(far, t),
                          f"{tag}_first_{first_name}_second_"
                          f"{'rs' if near_is_tp1 else 'tp1'}",
                          exit_level=far), True
        if c["ts"] - t["entry_ts"] > TIMEOUT_MS:
            return finish(rec, t, c,
                          first_r + 0.5 * sgn(c["c"], t),
                          f"{tag}_first_timeout"), True
        return None, False

    first_done = False
    first_r = 0.0
    first_name = ""
    for c in candles_after(data, t["symbol"], t["entry_ts"]):
        if not first_done:
            if sl_hit(c, t):
                return finish(rec, t, c, -1.0, f"{tag}_sl",
                              exit_level=t["sl"]), None
            if level_hit(c, near, t):
                first_r = 0.5 * sgn(near, t)
                first_name = "tp1" if near_is_tp1 else "rs"
                first_done = True
                # same candle: remainder may also exit (SL-BE / far target)
                done_rec, done = second_half(c, first_r, first_name)
                if done:
                    return done_rec, None
                continue
            if c["ts"] - t["entry_ts"] > TIMEOUT_MS:
                return finish(rec, t, c, sgn(c["c"], t),
                              f"{tag}_timeout"), None
        else:
            done_rec, done = second_half(c, first_r, first_name)
            if done:
                return done_rec, None
    return None, "open_at_data_end"


def sim_C(t, data, ext1, ext2, tag):
    """C1/C2 — split 50/50 at Fib extension targets of the H4 leg.
    Same staged structure as v1.1 (TP1 -> SL-BE -> TP2 / SL-BE / timeout,
    same-candle continuation after TP1)."""
    rec = base_record(t)
    tp1c, tp2c = fib_levels(t, ext1, ext2)
    rec["tp1_fib"] = tp1c
    rec["tp2_fib"] = tp2c
    # Guard (never triggered on the 69 control entries): if the Fib TP1
    # is already behind entry, the first half exits at entry (0R).
    tp1_behind = (tp1c <= t["entry"] if t["direction"] == "long"
                  else tp1c >= t["entry"])
    if tp1_behind:
        rec["tp1_fib_below_entry"] = True
    # ensure TP2 is beyond TP1 in trade direction
    if t["direction"] == "long":
        tp2c = max(tp2c, tp1c)
    else:
        tp2c = min(tp2c, tp1c)
    rec["tp2_fib"] = tp2c

    tp1_hit = False
    first_r = 0.0
    if tp1_behind:
        tp1_hit = True
        first_r = 0.0
    for c in candles_after(data, t["symbol"], t["entry_ts"]):
        if not tp1_hit:
            if sl_hit(c, t):
                return finish(rec, t, c, -1.0, f"{tag}_sl",
                              exit_level=t["sl"]), None
            if level_hit(c, tp1c, t):
                tp1_hit = True
                first_r = 0.5 * sgn(tp1c, t)
                # same-candle continuation (mirrors v1 backtest)
                if be_hit(c, t):
                    return finish(rec, t, c, first_r, f"{tag}_tp1_sl_be"), None
                if level_hit(c, tp2c, t):
                    return finish(rec, t, c,
                                  first_r + 0.5 * sgn(tp2c, t),
                                  f"{tag}_tp1_tp2", exit_level=tp2c), None
                if c["ts"] - t["entry_ts"] > TIMEOUT_MS:
                    return finish(rec, t, c,
                                  first_r + 0.5 * sgn(c["c"], t),
                                  f"{tag}_tp1_timeout"), None
                continue
            if c["ts"] - t["entry_ts"] > TIMEOUT_MS:
                return finish(rec, t, c, sgn(c["c"], t),
                              f"{tag}_timeout"), None
        else:
            if be_hit(c, t):
                return finish(rec, t, c, first_r, f"{tag}_tp1_sl_be"), None
            if level_hit(c, tp2c, t):
                return finish(rec, t, c,
                              first_r + 0.5 * sgn(tp2c, t),
                              f"{tag}_tp1_tp2", exit_level=tp2c), None
            if c["ts"] - t["entry_ts"] > TIMEOUT_MS:
                return finish(rec, t, c,
                              first_r + 0.5 * sgn(c["c"], t),
                              f"{tag}_tp1_timeout"), None
    return None, "open_at_data_end"


def sim_D(t, data, f, tag):
    """D1/D2 — TP1 = 1.5R (50%, as v1.1); remainder exits on 15M close
    retracing to Fib `f` of entry -> running extreme since entry, or
    TP2 Fib 161.8% if hit first, or SL-breakeven. Same-candle order
    (conservative): SL-BE, then TP2 (limit touch), then retrace (close)."""
    rec = base_record(t)
    rec["retrace_fib"] = f
    tp1, tp2 = t["tp1"], t["tp2"]
    # running extreme since entry, entry candle included
    c15 = candles_after(data, t["symbol"], t["entry_ts"])
    d = data[t["symbol"]]
    j = bisect.bisect_right(d["ts15"], t["entry_ts"])
    entry_candle = d["c15"][j - 1] if j > 0 else None
    if t["direction"] == "long":
        peak = entry_candle["h"] if entry_candle else t["entry"]
    else:
        peak = entry_candle["l"] if entry_candle else t["entry"]
    rec["peak_at_entry"] = peak

    def retrace_level():
        if t["direction"] == "long":
            return peak - f * (peak - t["entry"])
        return peak + f * (t["entry"] - peak)

    tp1_hit = False
    first_r = 0.0
    for c in c15:
        if t["direction"] == "long":
            peak = max(peak, c["h"])
        else:
            peak = min(peak, c["l"])
        if not tp1_hit:
            if sl_hit(c, t):
                return finish(rec, t, c, -1.0, f"{tag}_sl",
                              exit_level=t["sl"]), None
            if level_hit(c, tp1, t):
                tp1_hit = True
                first_r = 0.5 * sgn(tp1, t)
                # same-candle continuation (mirrors v1 backtest)
                if be_hit(c, t):
                    return finish(rec, t, c, first_r,
                                  f"{tag}_tp1_sl_be"), None
                if level_hit(c, tp2, t):
                    return finish(rec, t, c,
                                  first_r + 0.5 * sgn(tp2, t),
                                  f"{tag}_tp1_tp2", exit_level=tp2), None
                rl = retrace_level()
                if (c["c"] <= rl if t["direction"] == "long"
                        else c["c"] >= rl):
                    return finish(rec, t, c,
                                  first_r + 0.5 * sgn(c["c"], t),
                                  f"{tag}_tp1_retrace",
                                  exit_level=rl), None
                if c["ts"] - t["entry_ts"] > TIMEOUT_MS:
                    return finish(rec, t, c,
                                  first_r + 0.5 * sgn(c["c"], t),
                                  f"{tag}_tp1_timeout"), None
                continue
            if c["ts"] - t["entry_ts"] > TIMEOUT_MS:
                return finish(rec, t, c, sgn(c["c"], t),
                              f"{tag}_timeout"), None
        else:
            if be_hit(c, t):
                return finish(rec, t, c, first_r, f"{tag}_tp1_sl_be"), None
            if level_hit(c, tp2, t):
                return finish(rec, t, c,
                              first_r + 0.5 * sgn(tp2, t),
                              f"{tag}_tp1_tp2", exit_level=tp2), None
            rl = retrace_level()
            if (c["c"] <= rl if t["direction"] == "long"
                    else c["c"] >= rl):
                return finish(rec, t, c,
                              first_r + 0.5 * sgn(c["c"], t),
                              f"{tag}_tp1_retrace", exit_level=rl), None
            if c["ts"] - t["entry_ts"] > TIMEOUT_MS:
                return finish(rec, t, c,
                              first_r + 0.5 * sgn(c["c"], t),
                              f"{tag}_tp1_timeout"), None
    return None, "open_at_data_end"


def sim_staged(t, data, first_level, tag, remainder_mode="retrace", f=0.5,
               tp2_level=None):
    """Generic split-exit simulator for COMBINED variants.

    First 50% exits at `first_level` (a price level). Remainder exits:
      remainder_mode='retrace' (D-style): TP2 level, else 15M close
          retracing to Fib `f` of entry -> running extreme since entry,
          else SL-breakeven, else 7-day timeout.
      remainder_mode='tp2' (v1-style): TP2 level, else SL-breakeven,
          else 7-day timeout.
    Same-candle order and tie-breaking mirror v1/D: SL-BE, then TP2
    (limit touch), then retrace (close), then timeout.
    """
    rec = base_record(t)
    rec["first_level"] = first_level
    rec["remainder_mode"] = remainder_mode
    rec["retrace_fib"] = f
    rec["tp2_level"] = tp2_level
    tp1 = first_level
    tp2 = tp2_level
    c15 = candles_after(data, t["symbol"], t["entry_ts"])
    d = data[t["symbol"]]
    j = bisect.bisect_right(d["ts15"], t["entry_ts"])
    entry_candle = d["c15"][j - 1] if j > 0 else None
    if t["direction"] == "long":
        peak = entry_candle["h"] if entry_candle else t["entry"]
    else:
        peak = entry_candle["l"] if entry_candle else t["entry"]

    def retrace_level():
        if t["direction"] == "long":
            return peak - f * (peak - t["entry"])
        return peak + f * (t["entry"] - peak)

    def remainder_checks(c, first_r):
        """Post-first-half checks for one candle. Returns (record, done)."""
        if be_hit(c, t):
            return finish(rec, t, c, first_r, f"{tag}_tp1_sl_be"), True
        if tp2 is not None and level_hit(c, tp2, t):
            return finish(rec, t, c, first_r + 0.5 * sgn(tp2, t),
                          f"{tag}_tp1_tp2", exit_level=tp2), True
        if remainder_mode == "retrace":
            rl = retrace_level()
            if (c["c"] <= rl if t["direction"] == "long"
                    else c["c"] >= rl):
                return finish(rec, t, c, first_r + 0.5 * sgn(c["c"], t),
                              f"{tag}_tp1_retrace", exit_level=rl), True
        if c["ts"] - t["entry_ts"] > TIMEOUT_MS:
            return finish(rec, t, c, first_r + 0.5 * sgn(c["c"], t),
                          f"{tag}_tp1_timeout"), True
        return None, False

    tp1_hit = False
    first_r = 0.0
    for c in c15:
        if t["direction"] == "long":
            peak = max(peak, c["h"])
        else:
            peak = min(peak, c["l"])
        if not tp1_hit:
            if sl_hit(c, t):
                return finish(rec, t, c, -1.0, f"{tag}_sl",
                              exit_level=t["sl"]), None
            if level_hit(c, tp1, t):
                tp1_hit = True
                first_r = 0.5 * sgn(tp1, t)
                done_rec, done = remainder_checks(c, first_r)
                if done:
                    return done_rec, None
                continue
            if c["ts"] - t["entry_ts"] > TIMEOUT_MS:
                return finish(rec, t, c, sgn(c["c"], t),
                              f"{tag}_timeout"), None
        else:
            done_rec, done = remainder_checks(c, first_r)
            if done:
                return done_rec, None
    return None, "open_at_data_end"


def sim_BD1(t, data):
    """B+D1: first half at nearer of TP1 (1.5R) / R/S-nearest; remainder
    exits on retrace Fib 0.5, or TP2 Fib 161.8%, or SL-BE, or timeout."""
    rs = rs_level(data, t["symbol"], t["entry_ts"], t["direction"],
                  t["entry"], mode="nearest")
    if rs is None:
        return None, "no_rs_level"
    tp1 = t["tp1"]
    near = tp1 if abs(tp1 - t["entry"]) <= abs(rs - t["entry"]) else rs
    return sim_staged(t, data, near, "bd1", remainder_mode="retrace",
                      f=0.5, tp2_level=t["tp2"])


def sim_C1D1(t, data):
    """C1+D1: first half at Fib ext 127.2%; remainder exits on retrace
    Fib 0.5, or TP2 Fib 161.8%, or SL-BE, or timeout."""
    tp1c, tp2c = fib_levels(t, FIB_C1[0], FIB_C1[1])
    return sim_staged(t, data, tp1c, "c1d1", remainder_mode="retrace",
                      f=0.5, tp2_level=tp2c)

# ---------------------------------------------------------------- metrics
def t_stat(trades):
    """t-statistic of mean R (mean / SE). None if n < 2 or sd == 0."""
    if len(trades) < 2:
        return None
    xs = [t["outcome_R"] for t in trades]
    sd = statistics.stdev(xs)
    if sd == 0:
        return None
    return round(statistics.mean(xs) / (sd / len(xs) ** 0.5), 2)


def variant_summary(name, trades, skipped):
    is_t = [t for t in trades if t["period"] == "IS"]
    oos_t = [t for t in trades if t["period"] == "OOS"]
    return {
        "variant": name,
        "metrics_all": B.metrics(trades),
        "metrics_IS_2024": B.metrics(is_t),
        "metrics_OOS_2025": B.metrics(oos_t),
        "t_stat_all": t_stat(trades),
        "t_stat_IS": t_stat(is_t),
        "t_stat_OOS": t_stat(oos_t),
        "fee_adjusted_all": {str(k): B.fee_adjusted(trades, k)
                             for k in (0.0002, 0.0004)},
        "fee_adjusted_IS": {str(k): B.fee_adjusted(is_t, k)
                            for k in (0.0002, 0.0004)},
        "fee_adjusted_OOS": {str(k): B.fee_adjusted(oos_t, k)
                             for k in (0.0002, 0.0004)},
        "exit_reasons": dict(Counter(t["reason"] for t in trades)),
        "exit_reasons_IS": dict(Counter(t["reason"] for t in is_t)),
        "exit_reasons_OOS": dict(Counter(t["reason"] for t in oos_t)),
        "per_symbol_trades": {s: len([t for t in trades if t["symbol"] == s])
                              for s in B.SYMBOLS},
        "skipped": dict(skipped),
        "trades": trades,
    }


def run_variant(name, fn, entries, data):
    trades, skipped = [], Counter()
    for t in entries:
        rec, skip = fn(t, data)
        if skip:
            skipped[skip] += 1
        else:
            trades.append(rec)
    s = variant_summary(name, trades, skipped)
    m, o = s["metrics_all"], s["metrics_OOS_2025"]
    print(f"[v2] {name:8s} ALL avgR {m['avg_R']:+.3f} PF {m['profit_factor']} "
          f"n {m['trades']:3d} WR {m['win_rate']}% MDD {m['max_drawdown_R']}R | "
          f"OOS avgR {o['avg_R']:+.3f} PF {o['profit_factor']} n {o['trades']:3d} "
          f"WR {o['win_rate']}% | skipped {dict(skipped)}", flush=True)
    return s


# Variant registry: name -> simulator (t, data) -> (record, skip).
# Combos are added here after the primary results are reviewed.
VARIANTS = {
    "A": lambda t, d: sim_A(t, d),
    "B": lambda t, d: sim_B(t, d, rs_mode="nearest"),
    "C1": lambda t, d: sim_C(t, d, FIB_C1[0], FIB_C1[1], "c1"),
    "C2": lambda t, d: sim_C(t, d, FIB_C2[0], FIB_C2[1], "c2"),
    "D1": lambda t, d: sim_D(t, d, 0.5, "d1"),
    "D2": lambda t, d: sim_D(t, d, 0.618, "d2"),
}
DIAGNOSTICS = {
    # Not §1 variants; level definition differs (most-recent swing).
    "A-alt": lambda t, d: sim_A_alt(t, d),
    "B-alt": lambda t, d: sim_B(t, d, rs_mode="recent"),
}
COMBOS = {
    # Max 2 combined variants (task step 4): each combines two §1
    # components; recorded as combinations, never silently selected.
    "B+D1": lambda t, d: sim_BD1(t, d),
    "C1+D1": lambda t, d: sim_C1D1(t, d),
}


def sim_A_alt(t, data):
    """Diagnostic A with R/S = most recent confirmed H4 swing."""
    rec = base_record(t)
    rs = rs_level(data, t["symbol"], t["entry_ts"], t["direction"],
                  t["entry"], mode="recent")
    rec["rs_level"] = rs
    if rs is None:
        return None, "no_rs_level"
    rec["rs_dist_R"] = round(abs(rs - t["entry"]) / t["risk"], 3)
    if rec["rs_dist_R"] < RS_MIN_R:
        return None, "rs_too_close"
    for c in candles_after(data, t["symbol"], t["entry_ts"]):
        if sl_hit(c, t):
            return finish(rec, t, c, -1.0, "a_alt_sl",
                          exit_level=t["sl"]), None
        if level_hit(c, rs, t):
            return finish(rec, t, c, sgn(rs, t), "a_alt_rs_tp",
                          exit_level=rs), None
        if c["ts"] - t["entry_ts"] > TIMEOUT_MS:
            return finish(rec, t, c, sgn(c["c"], t), "a_alt_timeout"), None
    return None, "open_at_data_end"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-control", action="store_true",
                    help="reuse saved control_v11_repro.json instead of "
                         "re-running the original backtest")
    args = ap.parse_args()

    if args.skip_control and os.path.exists(CONTROL_FILE):
        print("[v2] reusing saved control run", flush=True)
        control = json.load(open(CONTROL_FILE))
        verification = {"reused_saved_control": True,
                        "note": "verification was done on the first run; "
                                "see v2_backtest_results.json"}
    else:
        control = run_control()
        verification = verify_control(control)

    entries = control["trades"]
    print(f"[v2] control entries for variant re-simulation: {len(entries)}",
          flush=True)

    print("[v2] loading klines for variant simulation ...", flush=True)
    data = load_variant_data()

    results = {
        "method": "own-method v2 — exit R/S + Fibonacci (comparator of v1.1)",
        "window": "2024-01-01..2025-10-31 (entries); warmup 2023 for "
                  "indicators only",
        "source": "Binance UM klines, data.binance.vision (monthly zips)",
        "symbols": B.SYMBOLS,
        "control_entries": len(entries),
        "entry_rule": "identical to v1.1 (score>=4, TP1 1.5R, SL zone "
                      "-0.25xATR(14) 1H); only the exit module differs",
        "verification_v11_reproduction": verification,
        "interpretations": [
            "A/B R/S level = NEAREST confirmed H4 fractal-5 swing high "
            "above entry (long) / swing low below entry (short); "
            "confirmed = index <= last-closed-H4 - 2 (no lookahead); "
            "level fixed at entry, never updated.",
            "B: no <0.5R skip (task scopes the skip to A only); first "
            "half at nearer of TP1 1.5R / R/S, second half at the other; "
            "SL->BE after first half; same-candle order SL-BE before "
            "second target (conservative).",
            "C1/C2 Fib targets measured from pullback extreme exactly "
            "like v1 TP2 (pullback_low +/- ext x leg).",
            "D1/D2 retrace measured from entry -> running extreme since "
            "entry (entry candle included), evaluated on 15M closes "
            "after TP1; same-candle order SL-BE, then TP2, then retrace.",
            "A-alt/B-alt (diagnostics): R/S = MOST RECENT confirmed H4 "
            "swing above/below entry, not nearest by price.",
            "B+D1 = first half at nearer of TP1 1.5R / R/S-nearest "
            "(B logic) + remainder on retrace Fib 0.5 / TP2 Fib 161.8% "
            "/ SL-BE (D1 logic). C1+D1 = first half at Fib ext 127.2% "
            "(C1 logic) + same D1 remainder. Both recorded as "
            "combinations, not as §1 variants.",
            "Variant results are per-trade exit comparisons on the "
            "identical 69 control entries; portfolio interactions "
            "(kill-switch, max-parallel) are NOT re-simulated per "
            "variant (they were applied once, during control entry "
            "generation).",
        ],
        "variants": {},
        "diagnostics": {},
    }

    # control itself, for the direct comparison table
    results["variants"]["v11_control"] = variant_summary(
        "v11_control", [dict(t) for t in entries], Counter())
    for name, fn in VARIANTS.items():
        results["variants"][name] = run_variant(name, fn, entries, data)
    for name, fn in COMBOS.items():
        results["variants"][name] = run_variant(name, fn, entries, data)
    for name, fn in DIAGNOSTICS.items():
        results["diagnostics"][name] = run_variant(name, fn, entries, data)

    with open(OUT_FILE, "w") as f:
        json.dump(results, f, indent=1)
    print(f"[v2] results saved to {OUT_FILE}", flush=True)

    print("\n[v2] SUMMARY TABLE (OOS = Jan-Oct 2025, decision metric):")
    hdr = f"{'variant':12s} {'n':>3s} {'nOOS':>4s} {'avgR':>7s} {'avgR_OOS':>9s} " \
          f"{'PF':>6s} {'PF_OOS':>7s} {'WR_OOS':>7s} {'MDD_OOS':>8s} {'t_OOS':>6s}"
    print(hdr)
    for name, s in results["variants"].items():
        m, o = s["metrics_all"], s["metrics_OOS_2025"]
        print(f"{name:12s} {m['trades']:3d} {o['trades']:4d} "
              f"{m['avg_R']:+7.3f} {o['avg_R']:+9.3f} "
              f"{str(m['profit_factor']):>6s} {str(o['profit_factor']):>7s} "
              f"{str(o['win_rate']):>7s} {str(o['max_drawdown_R']):>8s} "
              f"{str(s['t_stat_OOS']):>6s}")
    for name, s in results["diagnostics"].items():
        m, o = s["metrics_all"], s["metrics_OOS_2025"]
        print(f"{name:12s} {m['trades']:3d} {o['trades']:4d} "
              f"{m['avg_R']:+7.3f} {o['avg_R']:+9.3f} "
              f"{str(m['profit_factor']):>6s} {str(o['profit_factor']):>7s} "
              f"{str(o['win_rate']):>7s} {str(o['max_drawdown_R']):>8s} "
              f"{str(s['t_stat_OOS']):>6s}  (diagnostic)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
