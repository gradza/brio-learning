#!/usr/bin/env python3
"""Sensitivitas fill window — lanjutan backtest T2-5 (BUKAN backtest baru).

Lanjutan sensitivitas fill window (28 Nov 2026 ~10:10 WIB, atas permintaan
Melatix): screenshot chart PDF yang lebih jelas menunjukkan zona 4H FVG
~155,500-156,400 terbentuk di sekitar SATU candle displacement besar —
strict 3-candle vs void masih belum bisa dipisahkan dari gambar. Bila PDF
ternyata strict, varian PDF-murni adalah N-5a (bukan N-5b). N-5a/N-5a+1H
belum pernah diuji di window 4 jam/12 jam (sensitivitas sebelumnya hanya
N-5b, N-5b+1H, B-5d, B-5d+1H). Sensitivitas ini menutup celah itu supaya
keputusan forward test terlindungi di kedua pembacaan.

Uji: 1 jam (baseline, diambil dari fvg_results.json — TIDAK dihitung
ulang) vs 4 jam vs 12 jam, untuk 2 kombinasi saja: N-5a, N-5a+1H.

HANYA parameter fill window yang diubah (E.FILL_WINDOW, dalam candle 15M:
4 -> 16 -> 48). Semua aturan lain TETAP (definisi FVG/void/OTE, filter
1H, SL, TP, floor TP 1,5R arm luas, timeout 48 jam dari fill, jendela
pembentukan pola 8 candle). FILL_WINDOW terisolasi bersih di fvg_engine.py
(konstanta modul, dipakai hanya di 2 tempat sebagai deadline_idx) —
pola yang sama seperti sensitivity_tp2r.py (override E.TP_R_NARROW).
Batas atas 12 jam = setengah hari; di atas itu zona dianggap basi.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fvg_engine as E
import fvg_runner as FR

TAGS = ["N-5a", "N-5a+1H"]
WINDOWS = {  # label: candle 15M
    "1h": 4,
    "4h": 16,
    "12h": 48,
}
BASELINE_FILE = os.path.join(HERE, "fvg_results.json")

# --- diagnostik yang relevan untuk pertanyaan "apakah window panjang
# menaikkan invalidasi (zona jebol saat menunggu)?"
DIAG_KEYS = ["touches", "patterns_formed", "fills", "fill_expired",
             "invalidated", "anchor_invalidated", "window_expired",
             "pend_cancel_other_fill", "fills_after_break",
             "sweep_level_broken_after", "pattern_timeout",
             "tp_floor_skip", "bad_risk"]


def diag_pick(diag):
    return {k: diag.get(k) for k in DIAG_KEYS}


def verdict(s):
    return "LOLOS" if FR.passes_target(s) else "GAGAL"


def main():
    # --- baseline 1 jam: pakai angka yang ada, JANGAN hitung ulang
    with open(BASELINE_FILE) as f:
        base = json.load(f)
    results = {}
    for tag in TAGS:
        s = base[tag]
        results[f"{tag}@1h"] = {
            "tag": tag, "fill_window": "1h", "fill_window_candles": 4,
            "source": "fvg_results.json (baseline, tidak dihitung ulang)",
            "summary": s,
            "verdict": verdict(s),
            "diagnostics": diag_pick(s["diagnostics"]),
        }
    # --- verifikasi baseline sesuai REPORT.md (guard terhadap file salah)
    expect = {"N-5a": (0.072, 1.102, 353), "N-5a+1H": (-0.038, 0.948, 185)}
    for tag, (ar, pf, n) in expect.items():
        o = base[tag]["metrics_OOS_2025"]
        assert abs(o["avg_R"] - ar) < 0.002 and abs(o["profit_factor"] - pf) < 0.002 \
            and o["trades"] == n, f"baseline {tag} tidak cocok REPORT.md: {o}"
    print("[sens] baseline 1h terverifikasi vs REPORT.md", flush=True)

    print("[sens] loading precompute...", flush=True)
    t0 = time.time()
    pre, missing = E.load_all()
    timeline = E.build_timeline(pre)
    print(f"[sens] precompute {time.time()-t0:.0f}s; timeline "
          f"{len(timeline)} langkah", flush=True)
    if missing:
        print(f"[sens] NOTE missing: {missing}", flush=True)

    combos = {c["tag"]: c for c in E.COMBOS}
    for label, candles in (("4h", 16), ("12h", 48)):
        E.FILL_WINDOW = candles
        assert E.FILL_WINDOW == candles
        for tag in TAGS:
            combo = combos[tag]
            t1 = time.time()
            res = E.run_combo(pre, timeline, combo)
            s = FR.summarize(tag, combo, res)
            s["trades"] = res["trades"]
            key = f"{tag}@{label}"
            results[key] = {
                "tag": tag, "fill_window": label,
                "fill_window_candles": candles,
                "source": "sensitivity_fillwindow.py (E.FILL_WINDOW override)",
                "summary": s,
                "verdict": verdict(s),
                "diagnostics": diag_pick(s["diagnostics"]),
            }
            o, mi = s["metrics_OOS_2025"], s["metrics_IS_2024"]
            d = s["diagnostics"]
            print(f"[{key}] {time.time()-t1:.0f}s IS avgR={mi['avg_R']} "
                  f"n={mi['trades']} | OOS avgR={o['avg_R']} PF={o['profit_factor']} "
                  f"n={o['trades']} WR={o['win_rate']}% t={s['t_stat_OOS']} "
                  f"fee04={s['fee_adjusted_OOS_0.04pct']['avg_R_adj']} "
                  f"sig/d={s['signals_per_day_OOS']} | fills={d.get('fills')} "
                  f"expired={d.get('fill_expired')} inv={d.get('invalidated')} "
                  f"anchor_inv={d.get('anchor_invalidated')}", flush=True)

    E.FILL_WINDOW = 4  # kembalikan ke default spec
    out = {
        "meta": {
            "task": "sensitivitas fill window T2-5 LANJUTAN N-5a/N-5a+1H (1h baseline vs 4h vs 12h)",
            "combos": TAGS,
            "windows": WINDOWS,
            "note": ("Hanya E.FILL_WINDOW yang diubah. Data/engine/aturan lain "
                     "identik dengan backtest 12 kombinasi (REPORT.md). "
                     "Baseline 1h disalin dari fvg_results.json, tidak "
                     "dihitung ulang."),
            "target": ("OOS avg R >= +0.10 AND OOS PF >= 1.2 AND OOS n >= 30 "
                       "AND fee-adj OOS 0.04% > 0 AND IS avg R > 0"),
        },
        "results": results,
    }
    with open(os.path.join(HERE, "sensitivity_fillwindow_n5a.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("\n===== RINGKASAN per kombinasi x window =====")
    for tag in TAGS:
        for label in ("1h", "4h", "12h"):
            r = results[f"{tag}@{label}"]
            s = r["summary"]
            o, mi = s["metrics_OOS_2025"], s["metrics_IS_2024"]
            d = r["diagnostics"]
            print(f"{tag:8s}@{label:3s} {r['verdict']:5s} IS avgR={mi['avg_R']} "
                  f"n={mi['trades']:4d} | OOS avgR={o['avg_R']} PF={o['profit_factor']} "
                  f"n={o['trades']:4d} WR={o['win_rate']}% t={s['t_stat_OOS']} "
                  f"fee04={s['fee_adjusted_OOS_0.04pct']['avg_R_adj']} "
                  f"sig/d={s['signals_per_day_OOS']} | fills={d.get('fills')} "
                  f"expired={d.get('fill_expired')} inv={d.get('invalidated')} "
                  f"anchor_inv={d.get('anchor_invalidated')}")
    print(f"[sens] total {time.time()-t0:.0f}s; hasil di "
          "sensitivity_fillwindow_n5a.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
