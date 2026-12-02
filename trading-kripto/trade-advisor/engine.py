#!/usr/bin/env python3
"""Signal engine interface for Brio Trade Advisor.

The advisor NEVER hard-codes a trading system. It calls exactly one function:

    generate_signal(candles15, i, direction, ctx) -> signal dict | None

- candles15: chronological 15M candle dicts {ts,o,h,l,c,v}.
- i:         index of the signal candle (already closed).
- direction: "long" | "short".
- ctx:       dict of precomputed context the engine may use:
             {"ema21", "ema50", "ema200", "atr14", "rsi14",  # arrays aligned
              "swings", "fvgs",                               # to candles15
              "h1": [...], "h1_ema50": [...], "h1_idx": int,  # last closed 1H
              "h4": [...], "h4_ema50": [...], "h4_idx": int}  # last closed 4H

A signal dict MUST contain:
    {"direction", "entry", "sl", "tp1", "tp2", "risk", "risk_pct",
     "engine": "<name>", "metrics": {... engine-specific numbers ...}}

- entry: limit entry price (= signal candle close for the MK engine).
- sl:    stop price. risk = |entry - sl| (> 0).
- tp1:   first target (2R in the MK engine). tp2: second target
         (3R, or Fib 161.8% extension when it falls inside [TP1, 5R]).
- metrics: at least {"body_frac", "wick_frac", "vol_ratio_prev", "engulfing"}
  because the confluence scorer reads them (component 3 + 5).

Engines are registered in ENGINES below. Swap = change the engine name
(see README "Cara swap mesin ke own-method v1").
"""
import importlib

ENGINES = {
    # Interim engine (25 Nov 2026): MK-method rules. Used until own-method v1
    # lands at ~/workspace/brio-belajar/trading-kripto/own-method/METHOD-PLAN.md
    # + its scanner (cron own-method-compose, 25 Nov 07:00 WIB).
    "mk": "engine_mk",
    # Own-method v1 engine — register here once engine_ownmethod.py exists:
    # "own-method": "engine_ownmethod",
}


def load_engine(name):
    """Return the engine module for `name`, or raise a clear error."""
    if name not in ENGINES:
        known = ", ".join(sorted(ENGINES)) or "(none registered)"
        raise ValueError(
            "Engine '%s' tidak dikenal. Engine terdaftar: %s. "
            "Untuk own-method v1: buat engine_ownmethod.py yang mengimplementasi "
            "generate_signal(candles15, i, direction, ctx) lalu daftarkan di "
            "ENGINES pada engine.py." % (name, known))
    return importlib.import_module(ENGINES[name])
