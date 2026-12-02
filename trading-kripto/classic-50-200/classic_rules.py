#!/usr/bin/env python3
"""Rule engine for the classic 50/200 moving-average crossover method.

Two variants: EMA 50/200 and SMA 50/200. Daily timeframe, LONG-ONLY.
Golden cross = MA50 crosses above MA200 on the daily close.
Death cross  = MA50 crosses below MA200 on the daily close.

Conventions (same as the other methods in this workspace where applicable):
- EMA uses SMA seed (identical to mk_rules.ema): out[period-1] = mean(first period).
- A cross is detected ONLY on the close of a candle: MA50(d) > MA200(d) and
  MA50(d-1) <= MA200(d-1) is a golden cross on day d; the mirror is a death
  cross. Intra-day crosses are ignored (no lookahead, no repainting).
- Candles are dicts: {ts (ms, 00:00 UTC), o, h, l, c, v}, chronological.
- No API keys, no trading — pure math on candle arrays.
"""

MA_FAST = 50
MA_SLOW = 200


def sma(values, period):
    """Simple moving average. Returns list same length, None before first value."""
    out = [None] * len(values)
    if len(values) < period:
        return out
    window = sum(values[:period])
    out[period - 1] = window / period
    for i in range(period, len(values)):
        window += values[i] - values[i - period]
        out[i] = window / period
    return out


def ema(values, period):
    """EMA with SMA seed (same as mk_rules.ema). None before first value."""
    out = [None] * len(values)
    if len(values) < period:
        return out
    k = 2.0 / (period + 1)
    seed = sum(values[:period]) / period
    out[period - 1] = seed
    prev = seed
    for i in range(period, len(values)):
        prev = values[i] * k + prev * (1 - k)
        out[i] = prev
    return out


def compute_mas(closes, kind):
    """Returns (ma_fast, ma_slow) lists for kind 'ema' or 'sma'."""
    fn = ema if kind == "ema" else sma
    return fn(closes, MA_FAST), fn(closes, MA_SLOW)


def cross_on_day(ma_fast, ma_slow, i):
    """Cross detected on the close of candle i. Returns 'golden', 'death', or None.

    Golden: fast was <= slow yesterday, fast > slow today.
    Death:  fast was >= slow yesterday, fast < slow today.
    Equality yesterday counts as "not yet crossed" on either side, so a cross
    is only registered once (no double-counting on flat stretches).
    """
    if i < 1:
        return None
    f0, s0 = ma_fast[i - 1], ma_slow[i - 1]
    f1, s1 = ma_fast[i], ma_slow[i]
    if f0 is None or s0 is None or f1 is None or s1 is None:
        return None
    if f0 <= s0 and f1 > s1:
        return "golden"
    if f0 >= s0 and f1 < s1:
        return "death"
    return None


def compute_levels(signal_candle, tp_mult=2.0):
    """Entry/SL/TP for a long entry at the close of the signal (cross) candle.

    Entry = close of the cross candle. SL = low of the cross candle
    (same convention as MK-Daily: SL below the signal candle's low).
    TP = entry + tp_mult * R, R = entry - SL.
    Returns dict with entry/sl/tp/risk/risk_pct, or None if risk <= 0
    (doji-flat cross candle with low == close: no definable risk).
    """
    entry = signal_candle["c"]
    sl = signal_candle["l"]
    risk = entry - sl
    if risk <= 0:
        return None
    return {"entry": entry, "sl": sl, "tp": entry + tp_mult * risk,
            "risk": risk, "risk_pct": risk / entry * 100.0, "tp_mult": tp_mult}
