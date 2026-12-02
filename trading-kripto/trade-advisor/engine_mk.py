#!/usr/bin/env python3
"""Interim signal engine: MK-method (mkbijaksana) rules.

Wraps mk-method/mk_rules.py exactly as the production scanner does
(vol_mode="mult", avoid_on=True). This engine exists so the advisor runs
end-to-end TODAY; it is NOT the final system.

Swap rule (see engine.py + README): when own-method v1 lands, replace this
module's role with engine_ownmethod.py — the advisor code does not change,
only the --engine name.

TP2 rule (research S5): TP2 = 3R by default; if the Fib 161.8% extension of
the last impulse leg falls between TP1 (2R) and 5R from entry, TP2 uses the
Fib extension instead (noted in metrics as tp2_source).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "mk-method"))
import mk_rules as R  # noqa: E402
import analysis as A  # noqa: E402

NAME = "mk-method"


def generate_signal(candles15, i, direction, ctx):
    """MK-method signal on closed 15M candle i, or None if rules fail."""
    ema21 = ctx["ema21"]
    atr14 = ctx["atr14"]
    ev = R.evaluate(candles15, i, direction, ema21, atr14,
                    vol_mode="mult", avoid_on=True)
    if not ev["passed"]:
        return None
    lv = R.compute_levels(candles15, i, direction, ema21)
    if lv["risk"] is None or lv["risk"] <= 0:
        return None
    entry, risk = lv["entry"], lv["risk"]
    tp2, tp2_source = lv["tp2"], "3R"
    fib = A.fib_extension_1618(ctx["swings"], i, direction)
    if fib is not None:
        dist_r = abs(fib - entry) / risk
        if 2.0 < dist_r <= 5.0:
            tp2, tp2_source = fib, "fib-161.8%"
    return {
        "direction": direction,
        "entry": entry, "sl": lv["sl"], "tp1": lv["tp1"], "tp2": tp2,
        "risk": risk, "risk_pct": lv["risk_pct"],
        "engine": NAME,
        "metrics": {
            "body_frac": ev["metrics"].get("body_frac"),
            "wick_frac": ev["metrics"].get("wick_frac"),
            "vol_ratio_prev": ev["metrics"].get("vol_ratio_prev"),
            "engulfing": ev["metrics"].get("engulfing", False),
            "range_atr_ratio": ev["metrics"].get("range_atr_ratio"),
            "ext_pct": ev["metrics"].get("ext_pct"),
            "ema21": ema21[i],
            "atr": atr14[i],
            "tp2_source": tp2_source,
            "fib_1618": fib,
        },
    }
