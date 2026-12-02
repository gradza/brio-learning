#!/usr/bin/env python3
"""Per-symbol context for Brio Trade Advisor.

precompute() builds all indicator arrays once per symbol (cheap enough to
reuse across many signal evaluations in a backtest). build_context() assembles
the per-signal ctx dict the engine / confluence scorer / gates consume.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analysis as A  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "mk-method"))
import mk_rules as R  # noqa: E402


def precompute(candles15, candles1h=None, candles4h=None):
    """Indicator arrays + swing points + HTF index maps for one symbol."""
    closes15 = [c["c"] for c in candles15]
    pre = {
        "ema21": R.ema(closes15, 21),
        "ema50": R.ema(closes15, 50),
        "ema200": R.ema(closes15, 200),
        "atr14": R.atr(candles15, 14),
        "rsi14": A.rsi(closes15, 14),
        "swings": A.swing_points(candles15),
        "h1": candles1h or [],
        "h4": candles4h or [],
        "h1_ema50": R.ema([c["c"] for c in candles1h], 50) if candles1h else [],
        "h4_ema50": R.ema([c["c"] for c in candles4h], 50) if candles4h else [],
        "h1_map": A.htf_index_map(candles15, candles1h, 60) if candles1h else [],
        "h4_map": A.htf_index_map(candles15, candles4h, 240) if candles4h else [],
    }
    return pre


def build_context(candles15, idx, pre):
    """Per-signal ctx dict for candle index idx (must be a closed candle)."""
    h1_idx = pre["h1_map"][idx] if pre["h1_map"] else -1
    h4_idx = pre["h4_map"][idx] if pre["h4_map"] else -1
    htf1h = (A.ema50_vs_close(pre["h1"], pre["h1_ema50"], h1_idx)
             if h1_idx >= 0 else None)
    htf4h = (A.ema50_vs_close(pre["h4"], pre["h4_ema50"], h4_idx)
             if h4_idx >= 0 else None)
    return {
        "ema21": pre["ema21"], "ema50": pre["ema50"], "ema200": pre["ema200"],
        "atr14": pre["atr14"], "rsi14": pre["rsi14"],
        "swings": pre["swings"],
        "fvgs": A.find_fvgs(candles15, idx),
        "regime": A.trend_sequence(pre["swings"], idx)["regime"],
        "structure": A.last_break(candles15, pre["swings"], idx),
        "h1_idx": h1_idx, "h4_idx": h4_idx,
        "htf1h": htf1h, "htf4h": htf4h,
    }


def analyze(candles15, idx, direction, pre, engine_mod, min_conf=3,
            bear_case=True):
    """Full advisor pipeline for one (symbol, candle, direction).

    Returns {"verdict": "RECOMMEND"|"NO_TRADE", "signal"|None, "confluence"|None,
             "gates"|None, "bear_case"|None, "ctx": ctx}.
    """
    import confluence as C
    ctx = build_context(candles15, idx, pre)
    sig = engine_mod.generate_signal(candles15, idx, direction, ctx)
    if sig is None:
        return {"verdict": "NO_TRADE", "reason": "engine_no_signal",
                "signal": None, "confluence": None, "gates": None,
                "bear_case": [], "ctx": ctx}
    conf = C.score(candles15, idx, direction, ctx, sig["metrics"])
    gates = C.apply_gates(sig, conf, ctx["htf1h"], ctx["htf4h"], min_conf=min_conf)
    if not gates["passed"]:
        return {"verdict": "NO_TRADE", "reason": "gates_failed",
                "signal": sig, "confluence": conf, "gates": gates,
                "bear_case": [], "ctx": ctx}
    bc = (C.bear_case(sig, conf, ctx, ctx["htf1h"], ctx["htf4h"],
                      ctx["swings"], idx) if bear_case else [])
    return {"verdict": "RECOMMEND", "reason": None, "signal": sig,
            "confluence": conf, "gates": gates, "bear_case": bc, "ctx": ctx}
