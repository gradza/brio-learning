#!/usr/bin/env python3
"""Market analysis helpers for Brio Trade Advisor.

Pure math on candle dicts {ts, o, h, l, c, v} (chronological).
No API keys, no trading — indicators, swing points, FVG, market structure.

Reuses mk_rules.ema / mk_rules.atr (Wilder ATR) from the MK-method workdir
so indicator definitions stay identical to the scanners already in production.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "mk-method"))
import mk_rules as R  # noqa: E402


def rsi(closes, period=14):
    """Wilder's RSI. Returns list same length, None before first value."""
    out = [None] * len(closes)
    if len(closes) < period + 1:
        return out
    gains, losses = [], []
    for i in range(1, period + 1):
        d = closes[i] - closes[i - 1]
        gains.append(max(d, 0.0))
        losses.append(max(-d, 0.0))
    avg_g = sum(gains) / period
    avg_l = sum(losses) / period
    out[period] = 100.0 if avg_l == 0 else 100.0 - 100.0 / (1.0 + avg_g / avg_l)
    for i in range(period + 1, len(closes)):
        d = closes[i] - closes[i - 1]
        avg_g = (avg_g * (period - 1) + max(d, 0.0)) / period
        avg_l = (avg_l * (period - 1) + max(-d, 0.0)) / period
        out[i] = 100.0 if avg_l == 0 else 100.0 - 100.0 / (1.0 + avg_g / avg_l)
    return out


def swing_points(candles, lookback=2):
    """Fractal swing highs/lows.

    Swing high at i: h[i] is the max of h[i-lookback .. i+lookback].
    Swing low at i: l[i] is the min of l[i-lookback .. i+lookback].
    Returns list of {"i": idx, "price": float, "kind": "high"|"low"}.
    """
    out = []
    n = len(candles)
    for i in range(lookback, n - lookback):
        h, l = candles[i]["h"], candles[i]["l"]
        if all(h >= candles[j]["h"] for j in range(i - lookback, i + lookback + 1)):
            out.append({"i": i, "price": h, "kind": "high"})
        if all(l <= candles[j]["l"] for j in range(i - lookback, i + lookback + 1)):
            out.append({"i": i, "price": l, "kind": "low"})
    return out


def _last_n(swings, idx, kind, n):
    """Last n swings of `kind` with i <= idx (most recent first).

    Swings are chronological, so scanning backwards stops after a few entries.
    """
    out = []
    for s in reversed(swings):
        if s["i"] > idx:
            continue
        if s["kind"] == kind:
            out.append(s)
            if len(out) == n:
                break
    return out


def nearest_sr(swings, idx, price, direction, atr, max_dist_atr=1.5,
               lookback_candles=100):
    """Nearest swing S/R level for the trade direction.

    Long: nearest swing LOW at or below the price (support).
    Short: nearest swing HIGH at or above the price (resistance).
    Only swings formed within the last `lookback_candles` candles count.
    Returns {"price", "dist_atr", "age_candles"} or None.
    """
    if not atr or atr <= 0:
        return None
    best = None
    for s in reversed(swings):
        if s["i"] > idx:
            continue
        if idx - s["i"] > lookback_candles:
            break  # older entries are even older (list is chronological)
        if direction == "long" and s["kind"] == "low" and s["price"] <= price:
            dist = (price - s["price"]) / atr
            if dist <= max_dist_atr and (best is None or dist < best["dist_atr"]):
                best = {"price": s["price"], "dist_atr": dist,
                        "age_candles": idx - s["i"]}
        elif direction == "short" and s["kind"] == "high" and s["price"] >= price:
            dist = (s["price"] - price) / atr
            if dist <= max_dist_atr and (best is None or dist < best["dist_atr"]):
                best = {"price": s["price"], "dist_atr": dist,
                        "age_candles": idx - s["i"]}
    return best


def find_fvgs(candles, end_idx, lookback=100):
    """Fair Value Gaps in the window (end_idx-lookback .. end_idx].

    Bullish FVG at i: l[i] > h[i-2] (gap between h[i-2] and l[i]).
    Bearish FVG at i: h[i] < l[i-2] (gap between l[i-2] and h[i]).
    A gap counts as unfilled at end_idx if price has NOT traded through its
    whole zone since formation (bullish: min low since i stays above the gap
    bottom; bearish: max high since i stays below the gap top).
    Returns list of {"i", "direction", "top", "bottom", "filled"}.
    """
    out = []
    start = max(2, end_idx - lookback)
    for i in range(start, end_idx + 1):
        if candles[i]["l"] > candles[i - 2]["h"]:
            top, bottom = candles[i]["l"], candles[i - 2]["h"]
            filled = any(candles[j]["l"] <= bottom for j in range(i + 1, end_idx + 1))
            out.append({"i": i, "direction": "long", "top": top,
                        "bottom": bottom, "filled": filled})
        elif candles[i]["h"] < candles[i - 2]["l"]:
            top, bottom = candles[i - 2]["l"], candles[i]["h"]
            filled = any(candles[j]["h"] >= top for j in range(i + 1, end_idx + 1))
            out.append({"i": i, "direction": "short", "top": top,
                        "bottom": bottom, "filled": filled})
    return out


def nearest_fvg(fvgs, price, direction, atr, max_dist_atr=1.0):
    """Nearest UNFILLED FVG zone (trade direction) whose boundary is within
    `max_dist_atr` of the price. Returns the FVG dict + dist_atr or None."""
    if not atr or atr <= 0:
        return None
    best = None
    for f in fvgs:
        if f["direction"] != direction or f["filled"]:
            continue
        # distance from price to the nearest edge of the gap zone
        if f["bottom"] <= price <= f["top"]:
            dist = 0.0
        elif direction == "long":
            dist = (price - f["top"]) / atr if price > f["top"] else (f["bottom"] - price) / atr
        else:
            dist = (f["bottom"] - price) / atr if price < f["bottom"] else (price - f["top"]) / atr
        if dist <= max_dist_atr and (best is None or dist < best["dist_atr"]):
            best = {**f, "dist_atr": dist}
    return best


def trend_sequence(swings, idx):
    """Last swing sequence: HH/HL = uptrend, LH/LL = downtrend, mixed otherwise.

    Uses the last two swing highs and last two swing lows formed at or before idx.
    Returns {"regime": "up"|"down"|"mixed", "last_high", "last_low"}.
    """
    highs = _last_n(swings, idx, "high", 2)
    lows = _last_n(swings, idx, "low", 2)
    if len(highs) < 2 or len(lows) < 2:
        return {"regime": "mixed",
                "last_high": highs[0]["price"] if highs else None,
                "last_low": lows[0]["price"] if lows else None}
    hh = highs[0]["price"] > highs[1]["price"]
    hl = lows[0]["price"] > lows[1]["price"]
    ll = lows[0]["price"] < lows[1]["price"]
    lh = highs[0]["price"] < highs[1]["price"]
    if hh and hl:
        regime = "up"
    elif lh and ll:
        regime = "down"
    else:
        regime = "mixed"
    return {"regime": regime, "last_high": highs[0]["price"],
            "last_low": lows[0]["price"]}


def last_break(candles, swings, idx, lookback=20):
    """Most recent BoS (break of structure) within the last `lookback` candles.

    BoS up: a candle closed above the then-most-recent swing high.
    BoS down: a candle closed below the then-most-recent swing low.
    Returns {"kind": "bos_up"|"bos_down"|None, "at_i": idx|None, "level": float|None}.
    """
    for j in range(idx, max(idx - lookback, 1), -1):
        prior_highs = _last_n(swings, j - 1, "high", 1)
        prior_lows = _last_n(swings, j - 1, "low", 1)
        if prior_highs and candles[j]["c"] > prior_highs[0]["price"]:
            return {"kind": "bos_up", "at_i": j, "level": prior_highs[0]["price"]}
        if prior_lows and candles[j]["c"] < prior_lows[0]["price"]:
            return {"kind": "bos_down", "at_i": j, "level": prior_lows[0]["price"]}
    return {"kind": None, "at_i": None, "level": None}


def fib_extension_1618(swings, idx, direction):
    """161.8% extension of the last impulse leg (swing low -> swing high).

    Long: leg = last swing low -> last swing high; ext = high + 1.618*(high-low).
    Short: leg = last swing high -> last swing low; ext = low - 1.618*(high-low).
    Returns the extension price or None (not enough swings).
    """
    if not _last_n(swings, idx, "high", 1) or not _last_n(swings, idx, "low", 1):
        return None
    if direction == "long":
        lo_list = _last_n(swings, idx, "low", 1)
        if not lo_list:
            return None
        lo = lo_list[0]
        hi_list = [s for s in _last_n(swings, idx, "high", 5)
                   if s["i"] > lo["i"]]
        if not hi_list:
            return None
        hi = hi_list[0]
        return hi["price"] + 1.618 * (hi["price"] - lo["price"])
    hi_list = _last_n(swings, idx, "high", 1)
    if not hi_list:
        return None
    hi = hi_list[0]
    lo_list = [s for s in _last_n(swings, idx, "low", 5) if s["i"] > hi["i"]]
    if not lo_list:
        return None
    lo = lo_list[0]
    return lo["price"] - 1.618 * (hi["price"] - lo["price"])


def resample(candles, minutes):
    """Resample chronological 15m candles into `minutes`-minute candles.

    Groups of (minutes/15) candles aligned to wall-clock boundaries
    (group start ts % (minutes*60000) == 0). Only complete groups count.
    """
    per = minutes // 15
    out = []
    for k in range(0, len(candles) - per + 1, per):
        grp = candles[k:k + per]
        if grp[0]["ts"] % (minutes * 60000) != 0:
            continue
        out.append({"ts": grp[0]["ts"], "o": grp[0]["o"],
                    "h": max(x["h"] for x in grp), "l": min(x["l"] for x in grp),
                    "c": grp[-1]["c"], "v": sum(x["v"] for x in grp)})
    return out


def htf_index_map(candles, htf_candles, htf_minutes):
    """For each 15m candle index, the index of the last HTF candle fully
    closed before that 15m candle closed. -1 if none yet.

    Mirrors backtest.py's two-pointer mapping (htf candle counts once its
    close time <= the 15m candle's close time).
    """
    span_ms = htf_minutes * 60000
    out, p = [], -1
    for c in candles:
        end = c["ts"] + 900000  # 15m candle close time
        while p + 1 < len(htf_candles) and htf_candles[p + 1]["ts"] + span_ms <= end:
            p += 1
        out.append(p)
    return out


def ema50_vs_close(htf_candles, ema_arr, idx):
    """True if the HTF candle at idx closed on the trade side of its EMA 50.
    Returns (long_ok, short_ok, close, ema50) — either side may be False."""
    if idx < 0 or idx >= len(htf_candles) or ema_arr[idx] is None:
        return None
    c, e = htf_candles[idx]["c"], ema_arr[idx]
    return {"long_ok": c > e, "short_ok": c < e, "close": c, "ema50": e,
            "dist_pct": (c - e) / e * 100.0 if e else 0.0}
