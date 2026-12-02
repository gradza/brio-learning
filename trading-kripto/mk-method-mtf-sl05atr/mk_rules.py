"""Shared rule engine for the mkbijaksana-method scanner + backtest.

Method (post @mkbijaksana 2124782600489230734, 23 Nov 2026):
  Screening: futures top gainers (long) / top losers (short), 24h volume > $5M.
  Entry: 15M candle close above/below EMA 21; solid candle, small wick on the
  trade side, volume relatively large vs previous candle; optional engulfing;
  avoid candles that are too large / too extended.
  TP: close at 2-3x risk. SL: below entry candle or EMA 21, whichever closer.
  Entry via limit order at the signal-candle close.

Quantified thresholds (from the plan file — the plan is the authority):
  body >= 60% of candle range; wick on trade side <= 20% of range;
  volume >= 1.5x previous candle (variant A) or > 20-candle avg (variant B);
  avoid: range > 2x ATR(14) OR price > 3% beyond EMA 21;
  SL long = max(entry-candle low, EMA21); SL short = min(entry-candle high, EMA21);
  R = |entry - SL|; TP1 = entry +/- 2R; TP2 = entry +/- 3R.

Candles are dicts: {ts (ms), o, h, l, c, v} (all floats, chronological).
No API keys, no trading — pure math on candle arrays.
"""

EMA_PERIOD = 21
ATR_PERIOD = 14
VOL_AVG_WINDOW = 20
BODY_MIN = 0.60
WICK_MAX = 0.20
VOL_MULT = 1.5
AVOID_ATR_MULT = 2.0
AVOID_EXT_PCT = 0.03


def ema(values, period=EMA_PERIOD):
    """EMA with SMA seed. Returns list same length, None before first value."""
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
    """Wilder's ATR. Returns list same length, None before first value."""
    out = [None] * len(candles)
    if len(candles) < period + 1:
        return out
    trs = []
    for i in range(1, len(candles)):
        h, l, pc = candles[i]["h"], candles[i]["l"], candles[i - 1]["c"]
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    # trs[j] corresponds to candle j+1
    seed = sum(trs[:period]) / period
    out[period] = seed
    prev = seed
    for j in range(period, len(trs)):
        prev = (prev * (period - 1) + trs[j]) / period
        out[j + 1] = prev
    return out


def _engulfing(candles, i, direction):
    """True if candle i engulfs candle i-1 in the trade direction."""
    if i < 1:
        return False
    cur, prev = candles[i], candles[i - 1]
    if direction == "long":
        # prev red, cur green, cur body covers prev body
        return prev["c"] < prev["o"] and cur["c"] >= prev["o"] and cur["o"] <= prev["c"]
    return prev["c"] > prev["o"] and cur["c"] <= prev["o"] and cur["o"] >= prev["c"]


def evaluate(candles, i, direction, ema21, atr14, vol_mode="mult", avoid_on=True):
    """Evaluate the entry rules on closed candle i.

    vol_mode: 'mult' = volume >= 1.5x previous candle; 'avg20' = volume > 20-candle mean.
    Returns dict with passed (bool), failed (list of rule names), and metrics.
    """
    c = candles[i]
    rng = c["h"] - c["l"]
    failed = []
    m = {"range": rng}
    if rng <= 0:
        return {"passed": False, "failed": ["zero_range"], "metrics": m}
    e = ema21[i]
    if e is None:
        return {"passed": False, "failed": ["no_ema"], "metrics": m}

    if direction == "long":
        if not c["c"] > e:
            failed.append("close_above_ema21")
        body = (c["c"] - c["o"]) / rng
        wick = (c["h"] - c["c"]) / rng
        ext = (c["c"] - e) / e
    else:
        if not c["c"] < e:
            failed.append("close_below_ema21")
        body = (c["o"] - c["c"]) / rng
        wick = (c["c"] - c["l"]) / rng
        ext = (e - c["c"]) / e
    m["body_frac"] = body
    m["wick_frac"] = wick
    m["ext_pct"] = ext
    if body < BODY_MIN:
        failed.append("body_not_solid")
    if wick > WICK_MAX:
        failed.append("wick_too_big")

    # volume rule
    if i < 1:
        failed.append("no_prev_candle")
    else:
        vr = c["v"] / candles[i - 1]["v"] if candles[i - 1]["v"] > 0 else 0.0
        m["vol_ratio_prev"] = vr
        if vol_mode == "mult":
            if vr < VOL_MULT:
                failed.append("volume_not_big")
        else:
            if i < VOL_AVG_WINDOW:
                failed.append("not_enough_vol_history")
            else:
                avg = sum(x["v"] for x in candles[i - VOL_AVG_WINDOW:i]) / VOL_AVG_WINDOW
                m["vol_ratio_avg20"] = c["v"] / avg if avg > 0 else 0.0
                if c["v"] <= avg:
                    failed.append("volume_not_above_avg20")

    m["engulfing"] = _engulfing(candles, i, direction)

    # avoid filter: too-large candle or too extended
    a = atr14[i]
    m["atr"] = a
    if avoid_on and a:
        m["range_atr_ratio"] = rng / a if a > 0 else 0.0
        if rng > AVOID_ATR_MULT * a:
            failed.append("avoid_candle_too_large")
        if ext > AVOID_EXT_PCT:
            failed.append("avoid_too_extended")

    return {"passed": len(failed) == 0, "failed": failed, "metrics": m}


def compute_levels(candles, i, direction, ema21):
    """Entry (limit at signal close), SL, TP1 (2R), TP2 (3R), R. Returns dict."""
    c = candles[i]
    entry = c["c"]
    e = ema21[i]
    if direction == "long":
        sl = max(c["l"], e)
        r = entry - sl
        tp1, tp2 = entry + 2 * r, entry + 3 * r
    else:
        sl = min(c["h"], e)
        r = sl - entry
        tp1, tp2 = entry - 2 * r, entry - 3 * r
    return {"entry": entry, "sl": sl, "tp1": tp1, "tp2": tp2, "risk": r,
            "risk_pct": (r / entry * 100) if entry else 0.0}


def compute_levels_sl05atr(candles, i, direction, ema21, atr14):
    """VARIAN SL 0.5ATR (paper test paralel, 24 Nov 2026) — replikasi PERSIS
    sl_price('ema21-0.5atr') di sl_variants_backtest.py (mk-method/):
    long:  SL = EMA21 - 0.5 * ATR(14);  short: SL = EMA21 + 0.5 * ATR(14).
    ATR = Wilder's ATR(14) pada candle 15M (R.atr yang sama dengan backtest).
    TIDAK ada floor/cap — backtest tidak punya; satu-satunya guard adalah
    degenerate-risk (risk <= 0 atau risk/entry < 1e-5), ditegakkan caller.
    TP1 = entry +/- 2R, TP2 = entry +/- 3R, R = |entry - SL| (risiko baru)."""
    c = candles[i]
    entry = c["c"]
    e = ema21[i]
    a = atr14[i]
    if direction == "long":
        sl = e - 0.5 * a
        r = entry - sl
        tp1, tp2 = entry + 2 * r, entry + 3 * r
    else:
        sl = e + 0.5 * a
        r = sl - entry
        tp1, tp2 = entry - 2 * r, entry - 3 * r
    return {"entry": entry, "sl": sl, "tp1": tp1, "tp2": tp2, "risk": r,
            "risk_pct": (r / entry * 100) if entry else 0.0}


def htf_bias_ok(htf_candles, direction):
    """HTF bias: last closed 1H candle close vs its EMA 21 in trade direction.
    htf_candles: chronological 1H candles (dicts). Returns True/False."""
    if len(htf_candles) < EMA_PERIOD + 1:
        return False
    closes = [x["c"] for x in htf_candles]
    e = ema(closes, EMA_PERIOD)
    last, last_e = htf_candles[-1], e[-1]
    if last_e is None:
        return False
    return last["c"] > last_e if direction == "long" else last["c"] < last_e


def resample_1h(candles15):
    """Resample chronological 15m candles into 1h candles (4 x 15m)."""
    out = []
    for k in range(0, len(candles15) - 3, 4):
        grp = candles15[k:k + 4]
        # only complete groups aligned to the hour (ts % 3600000 == 0 start)
        if grp[0]["ts"] % 3600000 != 0:
            continue
        out.append({
            "ts": grp[0]["ts"], "o": grp[0]["o"], "h": max(x["h"] for x in grp),
            "l": min(x["l"] for x in grp), "c": grp[-1]["c"],
            "v": sum(x["v"] for x in grp),
        })
    return out
