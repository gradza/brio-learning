#!/usr/bin/env python3
"""Sensitivitas DI LUAR 12 kombinasi pra-daftar: N-5b (PDF murni, void)
dengan TP=2R, bukan 3R. Penulis PDF bilang 2RR juga bagus; spec v3 hanya
mencatat sentuhan 2R. Hasil ini BUKAN bagian dari vonis 12 kombinasi —
hanya menjawab apakah TP 2R lebih baik dari 3R untuk versi PDF murni.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fvg_engine as E
import fvg_runner as FR

E.TP_R_NARROW = 2.0
print("[sens] loading precompute...", flush=True)
pre, missing = E.load_all()
timeline = E.build_timeline(pre)
combo = {"tag": "N-5b-TP2R", "arm": "narrow", "fvg_type": "void", "h1": False}
res = E.run_combo(pre, timeline, combo)
s = FR.summarize("N-5b-TP2R", combo, res)
s["trades"] = res["trades"]
with open(os.path.join(HERE, "sensitivity_N5b_TP2R.json"), "w") as f:
    json.dump(s, f, indent=1)
m, o = s["metrics_all"], s["metrics_OOS_2025"]
print(f"[sens] N-5b TP=2R: ALL avgR={m['avg_R']} PF={m['profit_factor']} n={m['trades']} | "
      f"IS avgR={s['metrics_IS_2024']['avg_R']} n={s['metrics_IS_2024']['trades']} | "
      f"OOS avgR={o['avg_R']} PF={o['profit_factor']} n={o['trades']} WR={o['win_rate']}% "
      f"t={s['t_stat_OOS']} fee04={s['fee_adjusted_OOS_0.04pct']['avg_R_adj']} "
      f"sig/d OOS={s['signals_per_day_OOS']}")
print(f"[sens] diagnostics: {s['diagnostics']}")
