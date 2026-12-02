#!/usr/bin/env python3
"""Confluence score /5 + deterministic gates for Brio Trade Advisor.

Each of the 5 components is 0 or 1 with a MEASURABLE definition (see README
for the full table). No LLM judgement anywhere: the score and the gates are
plain Python arithmetic on candle arrays.

Components (all evaluated on the signal candle i, 15M unless stated):
  1. tren      -- EMA 21 and price on the same side of EMA 50 (15M).
  2. level     -- nearest swing S/R (support long / resistance short, last 100
                 candles) within 1.5x ATR of entry, OR entry within 1.0x ATR
                 of an unfilled FVG zone boundary in the trade direction.
  3. candle    -- body >= 75% of range OR engulfing in the trade direction
                 (strictly stronger than the engine minimum of 60%).
  4. momentum  -- RSI(14) 15M: long 50 < RSI < 75; short 25 < RSI < 50
                 (momentum with the trade, not overextended).
  5. volume    -- signal candle volume >= 1.5x previous candle AND above the
                 20-candle average volume.

Gates (all must pass for a recommendation):
  G1  confluence >= MIN_CONF (default 3/5).
  G2  HTF bias: last fully-closed 1H candle vs EMA 50 (1H) AND last
      fully-closed 4H candle vs EMA 50 (4H) must BOTH agree with direction
      ("jangan trade LTF melawan bias HTF", kurikulum L56/L62).
  G3  R:R: (TP1 - entry) / risk >= 1.5 (research S5; MK levels give exactly
      2.0, so this binds only for future engines with different levels).
  G4  SL sanity: risk > 0 and risk/entry >= 0.00001.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis as A  # noqa: E402

MIN_CONF = 3
MIN_RR = 1.5


def score(candles15, i, direction, ctx, engine_metrics):
    """Compute the /5 confluence score.

    ctx: dict with keys ema21, ema50, atr14, rsi14 (arrays aligned to
    candles15), swings (list), fvgs (list from analysis.find_fvgs).
    engine_metrics: dict from the signal engine (body_frac, wick_frac,
    vol_ratio_prev, engulfing).
    Returns {"score": int, "components": {name: 0|1}, "details": {...}}.
    """
    c = candles15[i]
    entry = c["c"]
    atr = ctx["atr14"][i]
    ema21, ema50 = ctx["ema21"][i], ctx["ema50"][i]
    rsi = ctx["rsi14"][i]
    comps, det = {}, {}

    # 1. tren -- EMA21 + price on the same side of EMA50 (15M)
    if ema21 is not None and ema50 is not None:
        if direction == "long":
            ok = ema21 > ema50 and entry > ema50
        else:
            ok = ema21 < ema50 and entry < ema50
        comps["tren"] = 1 if ok else 0
        det["tren"] = "EMA21 %.6g vs EMA50 %.6g, close %.6g" % (ema21, ema50, entry)
    else:
        comps["tren"] = 0
        det["tren"] = "EMA belum tersedia"

    # 2. level -- swing S/R within 1.5 ATR, or unfilled FVG boundary within 1 ATR
    sr = A.nearest_sr(ctx["swings"], i, entry, direction, atr)
    fvg = A.nearest_fvg(ctx["fvgs"], entry, direction, atr)
    ok = (sr is not None) or (fvg is not None)
    comps["level"] = 1 if ok else 0
    bits = []
    if sr is not None:
        bits.append("S/R swing %.6g (%.2f ATR, %d candle lalu)"
                    % (sr["price"], sr["dist_atr"], sr["age_candles"]))
    if fvg is not None:
        bits.append("FVG %s %.6g-%.6g (%.2f ATR)"
                    % (fvg["direction"], fvg["bottom"], fvg["top"], fvg["dist_atr"]))
    det["level"] = "; ".join(bits) if bits else "tidak ada S/R/FVG dekat"

    # 3. candle -- body >= 75% OR engulfing (stronger than engine min 60%)
    body = engine_metrics.get("body_frac", 0.0)
    eng = engine_metrics.get("engulfing", False)
    comps["candle"] = 1 if (body >= 0.75 or eng) else 0
    det["candle"] = "body %.0f%%, engulfing %s" % (body * 100, "ya" if eng else "tidak")

    # 4. momentum -- RSI(14) with the trade, not overextended
    if rsi is None:
        comps["momentum"] = 0
        det["momentum"] = "RSI belum tersedia"
    elif direction == "long":
        comps["momentum"] = 1 if 50 < rsi < 75 else 0
        det["momentum"] = "RSI(14) %.1f (long butuh 50-75)" % rsi
    else:
        comps["momentum"] = 1 if 25 < rsi < 50 else 0
        det["momentum"] = "RSI(14) %.1f (short butuh 25-50)" % rsi

    # 5. volume -- >= 1.5x prev candle AND above 20-candle average
    vr_prev = engine_metrics.get("vol_ratio_prev")
    vol_avg20 = None
    if i >= 20:
        avg = sum(x["v"] for x in candles15[i - 20:i]) / 20
        vol_avg20 = c["v"] / avg if avg > 0 else 0.0
    ok = (vr_prev is not None and vr_prev >= 1.5
          and vol_avg20 is not None and vol_avg20 > 1.0)
    comps["volume"] = 1 if ok else 0
    det["volume"] = ("vol %.2fx prev" % vr_prev) if vr_prev is not None else "vol n/a"
    if vol_avg20 is not None:
        det["volume"] += ", %.2fx avg20" % vol_avg20

    return {"score": sum(comps.values()), "components": comps, "details": det}


def apply_gates(signal, conf, htf1h, htf4h, min_conf=MIN_CONF):
    """Deterministic gates. Returns {"passed": bool, "failed": [gate names],
    "reasons": [human-readable strings]}.

    signal: dict with entry/sl/tp1/risk (risk = |entry - sl|).
    conf:   dict from score().
    htf1h/htf4h: dicts from analysis.ema50_vs_close() or None.
    """
    failed, reasons = [], []
    direction = signal["direction"]

    if conf["score"] < min_conf:
        failed.append("confluence")
        weak = [k for k, v in conf["components"].items() if v == 0]
        reasons.append("konfluensi %d/5 < %d/5 (lemah: %s)"
                       % (conf["score"], min_conf, ", ".join(weak)))
    for name, htf in (("1H EMA50", htf1h), ("4H EMA50", htf4h)):
        if htf is None:
            failed.append("htf_%s" % name.split()[0].lower())
            reasons.append("bias %s tidak bisa dihitung (data kurang)" % name)
            continue
        ok = htf["long_ok"] if direction == "long" else htf["short_ok"]
        if not ok:
            failed.append("htf_%s" % name.split()[0].lower())
            reasons.append("melawan bias %s (close %.6g vs EMA50 %.6g)"
                           % (name, htf["close"], htf["ema50"]))
    risk = signal["risk"]
    entry = signal["entry"]
    if risk is None or risk <= 0 or (entry and risk / entry < 0.00001):
        failed.append("sl_invalid")
        reasons.append("SL tidak valid (risk <= 0 atau terlalu kecil)")
    else:
        rr = abs(signal["tp1"] - entry) / risk
        if rr < MIN_RR:
            failed.append("rr")
            reasons.append("R:R %.2f < %.1f (TP1 terlalu dekat)" % (rr, MIN_RR))
    return {"passed": len(failed) == 0, "failed": failed, "reasons": reasons}


def bear_case(signal, conf, ctx, htf1h, htf4h, swings, idx):
    """Deterministic 'bear case': why this setup could fail.

    Assembled only from measured facts: weak score components, HTF distance,
    nearest opposing S/R, structure regime, RSI extremes.
    Returns a list of short strings (may be empty).
    """
    out = []
    direction = signal["direction"]
    for name, v in conf["components"].items():
        if v == 0:
            out.append("konfluensi '%s' lemah: %s" % (name, conf["details"][name]))
    for name, htf in (("1H", htf1h), ("4H", htf4h)):
        if htf is not None and abs(htf["dist_pct"]) > 3.0:
            out.append("harga %+.1f%% dari EMA50 %s -- rentan mean-reversion"
                       % (htf["dist_pct"], name))
    # nearest OPPOSING swing level between entry and TP1 (a wall the trade must cross)
    opp = "high" if direction == "long" else "low"
    entry, tp1 = signal["entry"], signal["tp1"]
    lo, hi = (entry, tp1) if direction == "long" else (tp1, entry)
    walls = []
    for s in reversed(swings):
        if s["i"] > idx:
            continue
        if idx - s["i"] > 200:
            break  # older levels are stale for the wall check
        if s["kind"] == opp and lo < s["price"] < hi:
            walls.append(s)
    if walls:
        w = max(walls, key=lambda s: s["i"])
        out.append("level swing %s %.6g menghadang antara entry dan TP1 (%d candle lalu)"
                   % (opp, w["price"], idx - w["i"]))
    reg = ctx.get("regime")
    if reg == "mixed":
        out.append("struktur pasar mixed (bukan HH/HL atau LH/LL yang bersih)")
    rsi = ctx["rsi14"][idx] if ctx.get("rsi14") else None
    if rsi is not None and ((direction == "long" and rsi >= 75)
                            or (direction == "short" and rsi <= 25)):
        out.append("RSI(14) %.1f ekstrem -- risiko chase di ujung gerakan" % rsi)
    return out
