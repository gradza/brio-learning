"""Shared rule engine for the mkbijaksana DAILY method (method #2) — scanner + backtest.

Method (post @mkbijaksana 2118663473454289118, "Tips trading buat karyawan #1"):
  Spot only, LONG only, DAILY timeframe. Check each morning after the daily
  close (07:00 WIB = 00:00 UTC). Buy coins forming a daily bullish engulfing
  candle. SL below the engulfing candle's low. Close when profit = 2x risk.
  Max 2 positions held at once.

Quantified thresholds (from METHOD-PLAN.md — the plan is the authority):
  STRICT engulfing: prev red, current green, open <= prev close AND
    close >= prev open (current body fully covers previous body).
  RELAXED engulfing: prev red, current green, close > prev open AND
    current body > previous body (open condition dropped).
  Entry = signal candle close. SL = signal candle low (variant: low * 0.995).
  R = entry - SL. TP = entry + 2R (base) or + 3R (variant).
  Timeout 14 days without TP/SL -> close at market.
  Max 2 concurrent positions (base variant); uncapped variant also tested.

Candles are dicts: {ts (ms), o, h, l, c, v} (all floats, chronological).
No API keys, no trading — pure math on candle arrays.
"""

SL_BUFFER = 0.005      # 0.5% below the signal candle low (variant only)
TIMEOUT_DAYS = 14      # close at market if neither TP nor SL hit within 14 days
MAX_POSITIONS = None   # no cap: the human "max 2 positions" rule does not apply to the bot (Melatix 23 Nov 22:26 WIB)


def is_bullish_engulfing(candles, i, mode="strict"):
    """True if daily candle i is a bullish engulfing of candle i-1.

    mode 'strict': prev red, cur green, cur open <= prev close, cur close >= prev open.
    mode 'relaxed': prev red, cur green, cur close > prev open, cur body > prev body.
    Returns dict with passed (bool) and metrics.
    """
    m = {}
    if i < 1:
        return {"passed": False, "metrics": m}
    cur, prev = candles[i], candles[i - 1]
    prev_body = prev["o"] - prev["c"]   # > 0 when prev is red
    cur_body = cur["c"] - cur["o"]      # > 0 when cur is green
    m["prev_red"] = prev["c"] < prev["o"]
    m["cur_green"] = cur["c"] > cur["o"]
    m["prev_body"] = prev_body
    m["cur_body"] = cur_body
    m["body_ratio"] = (cur_body / prev_body) if prev_body > 0 else 0.0
    if not m["prev_red"] or not m["cur_green"]:
        return {"passed": False, "metrics": m}
    if mode == "strict":
        passed = cur["o"] <= prev["c"] and cur["c"] >= prev["o"]
    elif mode == "relaxed":
        passed = cur["c"] > prev["o"] and cur_body > prev_body
    else:
        raise ValueError(f"unknown engulfing mode: {mode}")
    m["engulfing_mode"] = mode
    return {"passed": passed, "metrics": m}


def evaluate(candles, i, engulfing_mode="strict"):
    """Evaluate the daily entry rules on closed candle i. Returns signal dict or None."""
    ev = is_bullish_engulfing(candles, i, engulfing_mode)
    if not ev["passed"]:
        return None
    c = candles[i]
    return {"passed": True, "metrics": ev["metrics"], "candle": c}


def compute_levels(candle, tp_mult=2.0, sl_buffer=0.0):
    """Entry (buy at signal close), SL, TP, R. Returns dict."""
    entry = candle["c"]
    sl = candle["l"] * (1.0 - sl_buffer)
    r = entry - sl
    tp = entry + tp_mult * r
    return {"entry": entry, "sl": sl, "tp": tp, "tp_mult": tp_mult,
            "risk": r, "risk_pct": (r / entry * 100.0) if entry else 0.0}
