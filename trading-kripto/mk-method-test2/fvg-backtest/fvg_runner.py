#!/usr/bin/env python3
"""Runner backtest T2-5 — 12 kombinasi (RESEARCH ONLY).

Memuat precompute sekali, menjalankan tiap kombinasi lewat fvg_engine,
menghitung metrik IS/OOS + fee-adj + t-stat + frekuensi sinyal + sit-out,
dan menulis fvg_results.json (semua trade + ringkasan per kombinasi).

Pemakaian:
  python3 fvg_runner.py               # semua 12 kombinasi
  python3 fvg_runner.py --combo N-5b  # satu kombinasi saja (debug)
"""
import argparse
import json
import math
import os
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fvg_engine as E
import backtest as B


def t_stat(trades):
    if len(trades) < 2:
        return None
    xs = [t["outcome_R"] for t in trades]
    m = sum(xs) / len(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
    if sd == 0:
        return None
    return round(m / (sd / math.sqrt(len(xs))), 2)


def _pct(xs, q):
    if not xs:
        return None
    s = sorted(xs)
    i = min(len(s) - 1, max(0, int(q * len(s))))
    return round(s[i], 3)


def summarize(tag, combo, res):
    trades = res["trades"]
    is_tr = [t for t in trades if t["period"] == "IS"]
    oos_tr = [t for t in trades if t["period"] == "OOS"]
    m_all = B.metrics(trades)
    m_is = B.metrics(is_tr)
    m_oos = B.metrics(oos_tr)
    fa_oos = B.fee_adjusted(oos_tr, 0.0004)
    fa_is = B.fee_adjusted(is_tr, 0.0004)
    ent = res["entries"]
    out = {
        "tag": tag,
        "arm": combo["arm"],
        "combo": {k: v for k, v in combo.items() if k != "tag"},
        "entries_IS": ent["IS"], "entries_OOS": ent["OOS"],
        "signals_per_day_IS": round(ent["IS"] / E.DAYS_IS, 3),
        "signals_per_day_OOS": round(ent["OOS"] / E.DAYS_OOS, 3),
        "open_left_excluded": res["open_left"],
        "metrics_all": m_all,
        "metrics_IS_2024": m_is,
        "metrics_OOS_2025": m_oos,
        "t_stat_IS": t_stat(is_tr),
        "t_stat_OOS": t_stat(oos_tr),
        "fee_adjusted_IS_0.04pct": fa_is,
        "fee_adjusted_OOS_0.04pct": fa_oos,
        "exit_reasons_all": dict(Counter(t["reason"] for t in trades)),
        "exit_reasons_IS": dict(Counter(t["reason"] for t in is_tr)),
        "exit_reasons_OOS": dict(Counter(t["reason"] for t in oos_tr)),
        "per_symbol_trades": {s: len([t for t in trades if t["symbol"] == s])
                              for s in E.SYMBOLS},
        "diagnostics": res["diagnostics"],
    }
    if combo["arm"] == "narrow":
        for per, tr in (("IS", is_tr), ("OOS", oos_tr), ("ALL", trades)):
            n = len(tr)
            out[f"touched_2r_pct_{per}"] = (round(
                100.0 * sum(1 for t in tr if t["touched_2r"]) / n, 1)
                if n else None)
    if combo["arm"] == "broad":
        off = res.get("tp_r_offered", [])
        ent_r = res.get("tp_r_entered", [])
        out["tp_r_offered"] = {
            "n": len(off),
            "mean": round(sum(off) / len(off), 3) if off else None,
            "median": _pct(off, 0.5),
            "p10": _pct(off, 0.1), "p90": _pct(off, 0.9),
            "min": round(min(off), 3) if off else None,
            "max": round(max(off), 3) if off else None,
            "pct_below_floor_1.5R": (round(
                100.0 * sum(1 for x in off if x < 1.5) / len(off), 1)
                if off else None),
        }
        out["tp_r_entered"] = {
            "n": len(ent_r),
            "mean": round(sum(ent_r) / len(ent_r), 3) if ent_r else None,
            "median": _pct(ent_r, 0.5),
            "min": round(min(ent_r), 3) if ent_r else None,
            "max": round(max(ent_r), 3) if ent_r else None,
        }
        tot_none = sum(v[0] for v in res.get("sitout_steps", {}).values())
        tot_steps = sum(v[1] for v in res.get("sitout_steps", {}).values())
        out["sitout_bias_unclear_pct"] = (round(100.0 * tot_none / tot_steps, 2)
                                          if tot_steps else None)
    return out


def passes_target(s):
    o = s["metrics_OOS_2025"]
    f04 = s["fee_adjusted_OOS_0.04pct"]
    return (o["avg_R"] is not None and o["avg_R"] >= 0.10
            and o["profit_factor"] is not None and o["profit_factor"] >= 1.2
            and o["trades"] >= 30
            and f04.get("avg_R_adj") is not None and f04["avg_R_adj"] > 0
            and s["metrics_IS_2024"]["avg_R"] is not None
            and s["metrics_IS_2024"]["avg_R"] > 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--combo", default=None, help="jalankan 1 kombinasi saja")
    args = ap.parse_args()
    combos = [c for c in E.COMBOS
              if args.combo is None or c["tag"] == args.combo]
    if not combos:
        print("combo tidak dikenal:", args.combo)
        print("pilihan:", [c["tag"] for c in E.COMBOS])
        return 1
    print("[fvg] loading klines + precompute (Binance UM, warmup 2023 + "
          "window Jan 2024-Okt 2025)...", flush=True)
    t0 = time.time()
    pre, missing = E.load_all()
    timeline = E.build_timeline(pre)
    print(f"[fvg] precompute selesai {time.time()-t0:.0f}s; timeline "
          f"{len(timeline)} langkah 15M", flush=True)
    if missing:
        print(f"[fvg] NOTE missing archives ({len(missing)}): {missing}",
              flush=True)
    results = {}
    all_trades = []
    for combo in combos:
        t1 = time.time()
        print(f"\n===== {combo['tag']} ({combo['arm']}, "
              f"{combo.get('fvg_type', combo.get('pattern'))}, "
              f"1H={'ON' if combo['h1'] else 'OFF'}) =====", flush=True)
        res = E.run_combo(pre, timeline, combo)
        s = summarize(combo["tag"], combo, res)
        s["trades"] = res["trades"]
        results[combo["tag"]] = s
        all_trades += res["trades"]
        m, o = s["metrics_all"], s["metrics_OOS_2025"]
        print(f"[{combo['tag']}] {time.time()-t1:.0f}s entries "
              f"IS {s['entries_IS']} OOS {s['entries_OOS']} | "
              f"ALL avgR={m['avg_R']} PF={m['profit_factor']} n={m['trades']} | "
              f"IS avgR={s['metrics_IS_2024']['avg_R']} n={s['metrics_IS_2024']['trades']} | "
              f"OOS avgR={o['avg_R']} PF={o['profit_factor']} n={o['trades']} "
              f"WR={o['win_rate']}% t={s['t_stat_OOS']} "
              f"fee04={s['fee_adjusted_OOS_0.04pct']['avg_R_adj']} "
              f"sig/day OOS={s['signals_per_day_OOS']}", flush=True)
        print(f"[{combo['tag']}] diagnostics: {s['diagnostics']}", flush=True)
    passing = [t for t in results if passes_target(results[t])]
    results["_selection"] = {
        "target": ("OOS avg R >= +0.10 AND OOS PF >= 1.2 AND OOS n >= 30 AND "
                   "fee-adj OOS 0.04% > 0 AND IS avg R > 0"),
        "passing": passing,
        "caveat": ("OOS dipakai untuk seleksi -> angka pemenang optimistis "
                   "(data-snooping); forward test adalah validasi sebenarnya."),
    }
    with open(os.path.join(HERE, "fvg_results.json"), "w") as f:
        json.dump(results, f, indent=1)
    print("\n===== RINGKASAN =====")
    for tag, s in results.items():
        if tag.startswith("_"):
            continue
        o = s["metrics_OOS_2025"]
        print(f"{tag:9s} IS avgR {s['metrics_IS_2024']['avg_R']} "
              f"n {s['metrics_IS_2024']['trades']:3d} | OOS avgR {o['avg_R']} "
              f"PF {o['profit_factor']} n {o['trades']:3d} WR {o['win_rate']}% "
              f"t {s['t_stat_OOS']} fee04 {s['fee_adjusted_OOS_0.04pct']['avg_R_adj']} "
              f"sig/d {s['signals_per_day_OOS']}")
    print("passing target:", passing)
    print(f"[fvg] total {time.time()-t0:.0f}s; hasil di fvg_results.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
