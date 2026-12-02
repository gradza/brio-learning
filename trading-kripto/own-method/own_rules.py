#!/usr/bin/env python3
"""Rule engine for own-method v1 — "Brio Top-Down Confluence".

Method (METHOD-PLAN.md is the authority; this file implements it):
  Bias D1: close > EMA200(D1) AND bullish structure (last swing high >
  previous swing high AND last swing low > previous swing low; swing =
  fractal-5). Mirror for bearish. Else NO BIAS -> no trades.
  Zone H4: impulse leg (last swing low -> last swing high, leg >= 3x
  ATR(14) H4); golden zone = retracement 0.618-0.786 of the leg.
  Confluence score (need >= 4 since v1.1 revision 25 Nov 2026 — grid showed
  score>=3 fails OOS; see BACKTEST-REPORT.md §9):
    1. price pulled back into the golden zone
    2. S/R flip: zone overlaps (+/-0.5x ATR14 H4) a previous H4 swing high/low
    3. FVG (unfilled) or OB overlapping the zone
    4. EMA50 H4 inside the zone or within 0.5x ATR14 H4 of it
    5. round number (multiple of 10^(floor(log10(price))-1)) inside the zone
  Zone valid until H4 close below zone_low - 0.5x ATR14 H4, or 96h since
  the leg formed. One zone = max 1 trade.
  Timing 15M: after price touches the zone, wait for CHoCH (15M close breaks
  last swing high after a lower low) AND a reversal candle (bullish
  engulfing OR hammer) AND volume >= 1.5x previous 15M candle.
  Entry = close of the confirming candle.
  SL long = zone_low - 0.25x ATR(14) 1H. TP1 = entry + 1.5R (close 50%;
  v1.1 revision — v1.0 used 2R and failed OOS; see BACKTEST-REPORT.md §9).
  TP2 = pullback_low + 1.618 x leg (if TP2 <= TP1, all out at TP1).
  After TP1, remaining SL -> breakeven. Timeout 7 days for the remainder.

Candles are dicts: {ts (ms), o, h, l, c, v}, chronological.
Stdlib only. No API keys, no trading — pure math on candle arrays.
"""
import math

EMA200_PERIOD = 200
EMA50_PERIOD = 50
ATR_PERIOD = 14
LEG_MIN_ATR = 3.0
GOLDEN_LO = 0.618
GOLDEN_HI = 0.786
SCORE_MIN = 4
FIB_EXT = 1.618
TP1_R = 1.5
VOL_MULT = 1.5
ZONE_TTL_HOURS = 96
SL_ATR_BUFFER = 0.25
SR_ATR_TOL = 0.5


# ---------------------------------------------------------------- indicators
def ema(values, period):
    """EMA with SMA seed. List same length, None before first value."""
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


def atr(candles, period=ATR_PERIOD):
    """Wilder's ATR. List same length, None before first value."""
    out = [None] * len(candles)
    if len(candles) < period + 1:
        return out
    trs = []
    for i in range(1, len(candles)):
        h, l, pc = candles[i]["h"], candles[i]["l"], candles[i - 1]["c"]
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    seed = sum(trs[:period]) / period
    out[period] = seed
    prev = seed
    for j in range(period, len(trs)):
        prev = (prev * (period - 1) + trs[j]) / period
        out[j + 1] = prev
    return out


# ---------------------------------------------------------------- swings
def swing_fractals(candles):
    """Fractal-5 swings. Returns list of dicts {i, kind ('high'/'low'),
    price}. A swing at index i is only *known* once candle i+2 closes
    (callers must respect that: use fractals with i <= current_index - 2)."""
    out = []
    for i in range(2, len(candles) - 2):
        h, l = candles[i]["h"], candles[i]["l"]
        if (h > candles[i - 2]["h"] and h > candles[i - 1]["h"]
                and h > candles[i + 1]["h"] and h > candles[i + 2]["h"]):
            out.append({"i": i, "kind": "high", "price": h})
        if (l < candles[i - 2]["l"] and l < candles[i - 1]["l"]
                and l < candles[i + 1]["l"] and l < candles[i + 2]["l"]):
            out.append({"i": i, "kind": "low", "price": l})
    return out


def _last_two(swings, kind, before_i):
    """Last two swings of kind with index < before_i (fractal confirmed
    means swing index <= before_i - 2; caller passes before_i as the
    current candle index, so require swing i <= before_i - 2)."""
    xs = [s for s in swings if s["kind"] == kind and s["i"] <= before_i - 2]
    return xs[-2:] if len(xs) >= 2 else []


def daily_bias(d1, ema200, swings, i):
    """Bias as of closed D1 candle i. Returns 'long', 'short', or None."""
    e = ema200[i]
    if e is None:
        return None
    c = d1[i]["c"]
    hi2 = _last_two(swings, "high", i)
    lo2 = _last_two(swings, "low", i)
    if len(hi2) < 2 or len(lo2) < 2:
        return None
    hh = hi2[-1]["price"] > hi2[-2]["price"]
    hl = lo2[-1]["price"] > lo2[-2]["price"]
    ll = lo2[-1]["price"] < lo2[-2]["price"]
    lh = hi2[-1]["price"] < hi2[-2]["price"]
    if c > e and hh and hl:
        return "long"
    if c < e and lh and ll:
        return "short"
    return None


# ---------------------------------------------------------------- H4 zones
def round_step(price):
    """Round-number step: 10^(floor(log10(price)) - 1), e.g. BTC ~$1000,
    ETH ~$100, SOL ~$10. Computed from price, never assumed."""
    if price <= 0:
        return 0.0
    return 10.0 ** (math.floor(math.log10(price)) - 1)


def find_fvgs(h4):
    """Bullish FVGs: low[i] > high[i-2] (gap [high[i-2], low[i]]).
    Bearish FVGs: high[i] < low[i-2] (gap [high[i], low[i-2]]).
    Returns list of {i, kind, lo, hi}."""
    out = []
    for i in range(2, len(h4)):
        if h4[i]["l"] > h4[i - 2]["h"]:
            out.append({"i": i, "kind": "bull", "lo": h4[i - 2]["h"],
                        "hi": h4[i]["l"]})
        if h4[i]["h"] < h4[i - 2]["l"]:
            out.append({"i": i, "kind": "bear", "lo": h4[i]["h"],
                        "hi": h4[i - 2]["l"]})
    return out


def fvg_unfilled(fvg, h4, upto_i):
    """True if the gap has NOT been fully filled by candle upto_i:
    for a bull FVG, no later candle low <= gap bottom (fvg lo)."""
    if fvg["kind"] == "bull":
        return all(h4[j]["l"] > fvg["lo"] for j in range(fvg["i"] + 1, upto_i + 1))
    return all(h4[j]["h"] < fvg["hi"] for j in range(fvg["i"] + 1, upto_i + 1))


def _overlaps(a_lo, a_hi, b_lo, b_hi):
    return a_lo <= b_hi and b_lo <= a_hi


def build_zone(h4, swings, fvgs, ema50, atr14, i, direction):
    """Try to build a confluence zone as of closed H4 candle i.
    Returns a zone dict or None. The leg is the latest swing low -> swing
    high (long) pair; the zone is only *active* once price has pulled back
    into the golden zone (checked by the caller via zone_touch)."""
    if atr14[i] is None or ema50[i] is None:
        return None
    atr_h4 = atr14[i]
    if direction == "long":
        lows = [s for s in swings if s["kind"] == "low" and s["i"] <= i - 2]
        highs = [s for s in swings if s["kind"] == "high" and s["i"] <= i - 2]
        if not lows or not highs:
            return None
        leg_lo = lows[-1]
        # leg high: last swing high AFTER the leg low
        after = [s for s in highs if s["i"] > leg_lo["i"]]
        if not after:
            return None
        leg_hi = after[-1]
    else:
        highs = [s for s in swings if s["kind"] == "high" and s["i"] <= i - 2]
        lows = [s for s in swings if s["kind"] == "low" and s["i"] <= i - 2]
        if not highs or not lows:
            return None
        leg_hi = highs[-1]
        after = [s for s in lows if s["i"] > leg_hi["i"]]
        if not after:
            return None
        leg_lo = after[-1]
    leg = abs(leg_hi["price"] - leg_lo["price"])
    if leg < LEG_MIN_ATR * atr_h4:
        return None
    if direction == "long":
        zone_hi = leg_hi["price"] - GOLDEN_LO * leg
        zone_lo = leg_hi["price"] - GOLDEN_HI * leg
    else:
        zone_lo = leg_lo["price"] + GOLDEN_LO * leg
        zone_hi = leg_lo["price"] + GOLDEN_HI * leg
    zone = {"direction": direction, "leg_lo": leg_lo["price"],
            "leg_hi": leg_hi["price"], "leg_lo_i": leg_lo["i"],
            "leg_hi_i": leg_hi["i"],
            "leg_formed_ts": h4[leg_hi["i"]]["ts"] if direction == "long"
            else h4[leg_lo["i"]]["ts"],
            "zone_lo": zone_lo, "zone_hi": zone_hi,
            "atr_h4": atr_h4, "asof_i": i, "asof_ts": h4[i]["ts"],
            "traded": False}
    zone["score"], zone["score_detail"] = score_zone(
        zone, h4, swings, fvgs, ema50, atr14, i)
    return zone


def score_zone(zone, h4, swings, fvgs, ema50, atr14, i):
    """Score the 5 confluence components (1 point each) as of H4 candle i.
    Component 1 (pullback into golden zone) is scored by the caller, who
    knows whether price actually touched the zone; here it is scored as
    'price has traded inside the zone at or before i' (H4 low/high)."""
    direction = zone["direction"]
    z_lo, z_hi = zone["zone_lo"], zone["zone_hi"]
    atr_h4 = zone["atr_h4"]
    detail = {}
    # 1. pullback into golden zone (H4 candle traded inside it)
    if direction == "long":
        touched = any(h4[j]["l"] <= z_hi and h4[j]["h"] >= z_lo
                      for j in range(zone["leg_hi_i"], i + 1))
    else:
        touched = any(h4[j]["h"] >= z_lo and h4[j]["l"] <= z_hi
                      for j in range(zone["leg_lo_i"], i + 1))
    detail["golden_zone_touch"] = bool(touched)
    # 2. S/R flip: zone overlaps (+/-0.5 ATR) a previous H4 swing high/low
    #    (excluding the leg endpoints themselves)
    tol = SR_ATR_TOL * atr_h4
    sr = False
    for s in swings:
        if s["i"] <= i - 2 and s["i"] not in (zone["leg_lo_i"], zone["leg_hi_i"]):
            if z_lo - tol <= s["price"] <= z_hi + tol:
                sr = True
                break
    detail["sr_flip"] = sr
    # 3. FVG (unfilled, overlapping zone) or OB (swing-low candle range
    #    overlapping the zone for long; swing-high candle for short)
    fvg_ok = False
    for f in fvgs:
        if f["i"] > i:
            continue
        if direction == "long" and f["kind"] != "bull":
            continue
        if direction == "short" and f["kind"] != "bear":
            continue
        if not fvg_unfilled(f, h4, i):
            continue
        if _overlaps(f["lo"], f["hi"], z_lo, z_hi):
            fvg_ok = True
            break
    ob_candle = h4[zone["leg_lo_i"]] if direction == "long" else h4[zone["leg_hi_i"]]
    ob_ok = _overlaps(ob_candle["l"], ob_candle["h"], z_lo, z_hi)
    detail["fvg_or_ob"] = bool(fvg_ok or ob_ok)
    detail["fvg"] = bool(fvg_ok)
    detail["ob"] = bool(ob_ok)
    # 4. EMA50 H4 inside zone or within 0.5 ATR of it
    e50 = ema50[i]
    detail["ema50"] = bool(e50 is not None and z_lo - tol <= e50 <= z_hi + tol)
    # 5. round number inside the zone
    step = round_step((z_lo + z_hi) / 2.0)
    first = math.ceil(z_lo / step) * step if step > 0 else None
    detail["round_number"] = bool(step > 0 and first is not None and first <= z_hi)
    score = sum(1 for k in ("golden_zone_touch", "sr_flip", "fvg_or_ob",
                            "ema50", "round_number") if detail[k])
    return score, detail


def zone_invalidated(zone, h4, i):
    """True if the zone is dead as of closed H4 candle i: H4 close beyond
    zone_low - 0.5 ATR (long) / zone_high + 0.5 ATR (short), or 96h since
    the leg formed."""
    if h4[i]["ts"] - zone["leg_formed_ts"] > ZONE_TTL_HOURS * 3600 * 1000:
        return True
    tol = SR_ATR_TOL * zone["atr_h4"]
    if zone["direction"] == "long":
        return h4[i]["c"] < zone["zone_lo"] - tol
    return h4[i]["c"] > zone["zone_hi"] + tol


# ---------------------------------------------------------------- 15M timing
def _is_hammer(c, direction):
    rng = c["h"] - c["l"]
    if rng <= 0:
        return False
    body = abs(c["c"] - c["o"])
    if direction == "long":
        lower_wick = min(c["o"], c["c"]) - c["l"]
        upper = c["h"] - max(c["o"], c["c"])
        return (lower_wick >= 2 * body and c["c"] >= c["o"]
                and c["c"] >= c["l"] + 0.5 * rng and upper <= 0.25 * rng)
    upper_wick = c["h"] - max(c["o"], c["c"])
    lower = min(c["o"], c["c"]) - c["l"]
    return (upper_wick >= 2 * body and c["c"] <= c["o"]
            and c["c"] <= c["h"] - 0.5 * rng and lower <= 0.25 * rng)


def _is_engulfing(candles, i, direction):
    if i < 1:
        return False
    cur, prev = candles[i], candles[i - 1]
    if direction == "long":
        return (prev["c"] < prev["o"] and cur["c"] >= prev["o"]
                and cur["o"] <= prev["c"] and cur["c"] > cur["o"])
    return (prev["c"] > prev["o"] and cur["c"] <= prev["o"]
            and cur["o"] >= prev["c"] and cur["c"] < cur["o"])


def choch_and_reversal(c15, swings15, i, direction):
    """CHoCH + reversal + volume on closed 15M candle i.
    CHoCH long: close breaks the last swing high (fractal-5, confirmed)
    after a lower low (last swing low < previous swing low).
    Returns dict with passed flag and diagnostics."""
    c = c15[i]
    out = {"passed": False, "choch": False, "reversal": None,
           "vol_ratio": None, "swing_high": None}
    if i < 1:
        return out
    if direction == "long":
        hi2 = _last_two(swings15, "high", i)
        lo2 = _last_two(swings15, "low", i)
        if len(hi2) < 1 or len(lo2) < 2:
            return out
        last_hi = hi2[-1]["price"]
        lower_low = lo2[-1]["price"] < lo2[-2]["price"]
        out["swing_high"] = last_hi
        out["lower_low"] = lower_low
        if not (lower_low and c["c"] > last_hi):
            return out
    else:
        lo2 = _last_two(swings15, "low", i)
        hi2 = _last_two(swings15, "high", i)
        if len(lo2) < 1 or len(hi2) < 2:
            return out
        last_lo = lo2[-1]["price"]
        higher_high = hi2[-1]["price"] > hi2[-2]["price"]
        out["swing_high"] = last_lo
        out["lower_low"] = higher_high
        if not (higher_high and c["c"] < last_lo):
            return out
    out["choch"] = True
    if _is_engulfing(c15, i, direction):
        out["reversal"] = "engulfing"
    elif _is_hammer(c, direction):
        out["reversal"] = "hammer"
    else:
        return out
    prev_v = c15[i - 1]["v"]
    vr = c["v"] / prev_v if prev_v > 0 else 0.0
    out["vol_ratio"] = vr
    if vr < VOL_MULT:
        return out
    out["passed"] = True
    return out


def compute_levels(zone, pullback_low, entry, atr1h, direction):
    """Entry/SL/TP1/TP2/R for a confirmed signal. pullback_low = lowest
    price reached during the pullback (H4 lows since the leg high/low).
    TP2 = pullback_low + 1.618 x leg (long); mirror for short.
    If TP2 <= TP1 (long), TP2 = TP1 (no split)."""
    leg = zone["leg_hi"] - zone["leg_lo"]
    if direction == "long":
        sl = zone["zone_lo"] - SL_ATR_BUFFER * atr1h
        r = entry - sl
        tp1 = entry + TP1_R * r
        tp2 = pullback_low + FIB_EXT * leg
        if tp2 <= tp1:
            tp2 = tp1
    else:
        sl = zone["zone_hi"] + SL_ATR_BUFFER * atr1h
        r = sl - entry
        tp1 = entry - TP1_R * r
        tp2 = pullback_low - FIB_EXT * leg
        if tp2 >= tp1:
            tp2 = tp1
    return {"entry": entry, "sl": sl, "tp1": tp1, "tp2": tp2, "risk": r,
            "risk_pct": (r / entry * 100.0) if entry else 0.0,
            "rr_tp1": TP1_R,
            "rr_tp2": abs(tp2 - entry) / r if r > 0 else 0.0}


# ---------------------------------------------------------------- self-tests
def _self_test():
    # (a) EMA-21 on candle 21 must equal SMA-21 of the first 21 closes.
    closes = [100.0 + i for i in range(30)]
    e = ema(closes, 21)
    sma21 = sum(closes[:21]) / 21
    assert e[20] is not None and abs(e[20] - sma21) < 1e-9, \
        f"EMA seed mismatch: {e[20]} vs SMA {sma21}"
    assert e[19] is None
    # ATR(14) seed = mean of first 14 TRs
    cs = [{"o": 100 + i, "h": 102 + i, "l": 99 + i, "c": 101 + i, "v": 1.0,
           "ts": i} for i in range(20)]
    a = atr(cs, 14)
    trs = [max(cs[j]["h"] - cs[j]["l"], abs(cs[j]["h"] - cs[j - 1]["c"]),
               abs(cs[j]["l"] - cs[j - 1]["c"])) for j in range(1, 15)]
    assert abs(a[14] - sum(trs) / 14) < 1e-9, f"ATR seed mismatch: {a[14]}"
    # fractal-5 swing detection
    f = [{"o": 0, "h": h, "l": l, "c": 0, "v": 1, "ts": i}
         for i, (h, l) in enumerate(
             [(10, 9), (11, 10), (12, 11), (15, 12), (13, 11),
              (12, 10), (11, 9), (10, 8), (9, 7), (10, 8)])]
    sw = swing_fractals(f)
    assert any(s["i"] == 3 and s["kind"] == "high" and s["price"] == 15 for s in sw), sw
    # hammer detection
    ham = {"o": 100, "h": 101, "l": 90, "c": 100.5, "v": 10, "ts": 0}
    assert _is_hammer(ham, "long")
    print("[own_rules] self-test OK: EMA seed == SMA-21, ATR seed OK, "
          "fractal-5 + hammer OK")


if __name__ == "__main__":
    _self_test()
