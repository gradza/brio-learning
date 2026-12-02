#!/usr/bin/env python3
"""Grid parameter T2-5 — eksplorasi offline 30 Nov 2026 (BUKAN backtest baru).

Latar: forward test live T2-5 (28 Nov-2 Des 2026) buruk di lengan broad
(B-5d live 69 closed avg -0,376R vs backtest OOS +0,516R). Melatix menilai
metodenya secara logika masuk akal -> coba kombinasi parameter yang lebih
pas, OFFLINE, untuk varian BARU di forward test berikutnya. Test live
TIDAK disentuh.

Engine: fvg_engine_param.py (salinan fvg_engine.py + parameterisasi
OTE_LO/OTE_HI, SWEEP_DIST_ATR, TP_FIXED_R, NARROW_SL_BUFFER;
fvg_engine.py ASLI TIDAK DIUBAH).

Konfigurasi dasar semua grid: fill window 4 JAM (16 candle 15M, = live),
timeout fixed 48 jam, universe 15 simbol Binance yang sama, IS 2024 /
OOS Jan-Okt 2025, fee 0,04%, risk 0,5%. Satu faktor diubah per kombinasi
dari baseline (kecuali follow-up 2 faktor, ditandai).

Grid (13 kombinasi):
  B-5d (broad OTE, tanpa 1H):
    B5d-base   baseline (OTE 0.618-0.79, buf 0.25%, floor 1.5R, sweep 0.5 ATR)
    B5d-ote050 OTE 0.50-0.618 (zona lebih dangkal / dekat ekstrem run)
    B5d-ote079 OTE 0.786-0.886 (zona lebih dalam / dekat swept level)
    B5d-buf0   SL buffer 0% (SL tepat di swept level)
    B5d-buf050 SL buffer 0.5%
    B5d-floor2 TP floor 2.0R (skip pool < 2R)
    B5d-tp3    TP tetap 3R (pool hanya wajib ada, TP tidak ikut pool)
    B5d-sweep1 jarak sweep ke pool 1.0x ATR(4H) (lebih longgar)
  N-5b (narrow void, tanpa 1H):
    N5b-base   baseline (TP 3R, SL swing, void >= 0.5 ATR)
    N5b-tp2    TP tetap 2R (baru di fill 4h; di 1h sudah diuji: +0,085R)
    N5b-tp4    TP tetap 4R
    N5b-slbuf  SL swing + buffer 0.25%
    N5b-w1     lebar void minimum 1.0x ATR (precompute terpisah)

Verifikasi: B5d-base & N5b-base HARUS cocok trade-level dengan
sensitivity_fillwindow.json @4h (baseline yang sama). Bila tidak cocok,
script berhenti (engine param tidak faithful).

Pemakaian:
  python3 param_grid.py --smoke    # hanya 2 baseline + verifikasi
  python3 param_grid.py            # grid penuh (13 kombinasi)
  python3 param_grid.py --extra    # grid penuh + follow-up (lihat EXTRA)
"""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fvg_engine_param as E
import fvg_runner as FR

FILL_WINDOW_CANDLES = 16  # 4 jam = konfigurasi live
FILL_FILE = os.path.join(HERE, "sensitivity_fillwindow.json")

DEFAULTS = {
    "OTE_LO": 0.618, "OTE_HI": 0.79, "SWEEP_DIST_ATR": 0.5,
    "TP_FIXED_R": None, "NARROW_SL_BUFFER": 0.0,
    "SL_BUFFER": 0.0025, "TP_FLOOR_R": 1.5, "TP_R_NARROW": 3.0,
    "MIN_WIDTH_ATR": 0.5,
}

# key, combo-tag, overrides (None = default), catatan
GRID = [
    ("B5d-base", "B-5d", {}, "baseline 4h (verifikasi)"),
    ("B5d-ote050", "B-5d", {"OTE_LO": 0.50, "OTE_HI": 0.618}, "OTE 0.50-0.618"),
    ("B5d-ote079", "B-5d", {"OTE_LO": 0.786, "OTE_HI": 0.886}, "OTE 0.786-0.886"),
    ("B5d-buf0", "B-5d", {"SL_BUFFER": 0.0}, "SL buffer 0%"),
    ("B5d-buf050", "B-5d", {"SL_BUFFER": 0.005}, "SL buffer 0.5%"),
    ("B5d-floor2", "B-5d", {"TP_FLOOR_R": 2.0}, "TP floor 2.0R"),
    ("B5d-tp3", "B-5d", {"TP_FIXED_R": 3.0}, "TP tetap 3R"),
    ("B5d-sweep1", "B-5d", {"SWEEP_DIST_ATR": 1.0}, "sweep-pool 1.0 ATR"),
    ("N5b-base", "N-5b", {}, "baseline 4h (verifikasi)"),
    ("N5b-tp2", "N-5b", {"TP_R_NARROW": 2.0}, "TP 2R"),
    ("N5b-tp4", "N-5b", {"TP_R_NARROW": 4.0}, "TP 4R"),
    ("N5b-slbuf", "N-5b", {"NARROW_SL_BUFFER": 0.0025}, "SL swing + 0.25%"),
    ("N5b-w1", "N-5b", {"MIN_WIDTH_ATR": 1.0}, "void min 1.0 ATR"),
]

# Follow-up 2 faktor — HANYA dijalankan dengan --extra, setelah melihat
# hasil grid 1 faktor (diisi manual berdasarkan pemenang 1 faktor).
EXTRA = [
    ("B5d-ote079-buf0", "B-5d", {"OTE_LO": 0.786, "OTE_HI": 0.886, "SL_BUFFER": 0.0}, "OTE dalam + buf 0% (2 pemenang 1-faktor)"),
    ("B5d-buf0-floor2", "B-5d", {"SL_BUFFER": 0.0, "TP_FLOOR_R": 2.0}, "buf 0% + floor 2R"),
]


def apply_params(over):
    p = dict(DEFAULTS)
    p.update(over)
    E.OTE_LO = p["OTE_LO"]
    E.OTE_HI = p["OTE_HI"]
    E.SWEEP_DIST_ATR = p["SWEEP_DIST_ATR"]
    E.TP_FIXED_R = p["TP_FIXED_R"]
    E.NARROW_SL_BUFFER = p["NARROW_SL_BUFFER"]
    E.SL_BUFFER = p["SL_BUFFER"]
    E.TP_FLOOR_R = p["TP_FLOOR_R"]
    E.TP_R_NARROW = p["TP_R_NARROW"]
    E.FILL_WINDOW = FILL_WINDOW_CANDLES
    E.TIMEOUT_MODE = "fixed"
    return p


def trade_key(t):
    return (t["symbol"], t["entry_ts"], round(t["outcome_R"], 4), t["reason"])


def verify_baseline(key, tag, summary):
    """Bandingkan trade-level vs sensitivity_fillwindow.json @4h."""
    with open(FILL_FILE) as f:
        base = json.load(f)
    ref = base["results"][f"{tag}@4h"]["summary"]
    mine = sorted(trade_key(t) for t in summary["trades"])
    theirs = sorted(trade_key(t) for t in ref["trades"])
    ok = mine == theirs
    print(f"[verify] {key}: trade-level identik dengan {tag}@4h: {ok} "
          f"(n saya={len(mine)}, n ref={len(theirs)})", flush=True)
    if not ok:
        sm = set(mine) ^ set(theirs)
        print(f"[verify] SELISIH {len(sm)} trade, contoh: {list(sm)[:5]}",
              flush=True)
    return ok


def run_grid(grid, pre_by_width, timeline):
    combos = {c["tag"]: c for c in E.COMBOS}
    results = {}
    for key, tag, over, note in grid:
        width = over.get("MIN_WIDTH_ATR", 0.5)
        pre = pre_by_width[width]
        p = apply_params(over)
        assert E.FILL_WINDOW == FILL_WINDOW_CANDLES
        combo = combos[tag]
        t1 = time.time()
        res = E.run_combo(pre, timeline, combo)
        s = FR.summarize(tag, combo, res)
        s["trades"] = res["trades"]
        s["grid_key"] = key
        s["params"] = {k: p[k] for k in
                       ("OTE_LO", "OTE_HI", "SWEEP_DIST_ATR", "TP_FIXED_R",
                        "NARROW_SL_BUFFER", "SL_BUFFER", "TP_FLOOR_R",
                        "TP_R_NARROW", "MIN_WIDTH_ATR")}
        s["params"]["FILL_WINDOW_candles"] = FILL_WINDOW_CANDLES
        s["params"]["note"] = note
        s["verdict"] = "LOLOS" if FR.passes_target(s) else "GAGAL"
        results[key] = s
        o, mi = s["metrics_OOS_2025"], s["metrics_IS_2024"]
        print(f"[{key}] {time.time()-t1:.0f}s {s['verdict']:5s} "
              f"IS avgR={mi['avg_R']} n={mi['trades']} | "
              f"OOS avgR={o['avg_R']} PF={o['profit_factor']} n={o['trades']} "
              f"WR={o['win_rate']}% t={s['t_stat_OOS']} "
              f"fee04={s['fee_adjusted_OOS_0.04pct']['avg_R_adj']} "
              f"sig/d={s['signals_per_day_OOS']} MDD={o['max_drawdown_R']} | "
              f"{note}", flush=True)
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--extra", action="store_true")
    args = ap.parse_args()

    grid = GRID
    if args.smoke:
        grid = [g for g in GRID if g[0] in ("B5d-base", "N5b-base")]
    elif args.extra:
        grid = GRID + EXTRA

    widths = sorted({g[2].get("MIN_WIDTH_ATR", 0.5) for g in grid})
    print("[grid] precompute per lebar void:", widths, flush=True)
    t0 = time.time()
    pre_by_width = {}
    timeline = None
    for w in widths:
        E.MIN_WIDTH_ATR = w
        pre, missing = E.load_all()
        if timeline is None:
            timeline = E.build_timeline(pre)
        pre_by_width[w] = pre
        print(f"[grid] precompute lebar {w} selesai {time.time()-t0:.0f}s; "
              f"timeline {len(timeline)} langkah", flush=True)
        if missing:
            print(f"[grid] NOTE missing: {missing}", flush=True)

    results = run_grid(grid, pre_by_width, timeline)

    # --- verifikasi baseline (hanya bila baseline ada di grid ini)
    ok_all = True
    for key, tag in (("B5d-base", "B-5d"), ("N5b-base", "N-5b")):
        if key in results:
            ok = verify_baseline(key, tag, results[key])
            ok_all = ok_all and ok
    if not ok_all:
        print("[grid] VERIFIKASI GAGAL — engine param tidak faithful; "
              "BERHENTI, jangan pakai hasil ini.", flush=True)
        return 2

    passing = [k for k, s in results.items() if s["verdict"] == "LOLOS"]
    out = {
        "meta": {
            "task": "grid parameter T2-5 (30 Nov 2026) — offline, untuk varian baru",
            "engine": "fvg_engine_param.py (salinan fvg_engine.py + parameterisasi)",
            "fill_window": "4h (16 candle 15M, = live)",
            "timeout": "fixed 48h",
            "universe": "15 simbol Binance, sama seperti backtest 12 kombinasi",
            "periods": "IS 2024 / OOS Jan-Okt 2025",
            "fee": "0.04% (dilaporkan terpisah)",
            "target": ("OOS avg R >= +0.10 AND OOS PF >= 1.2 AND OOS n >= 30 "
                       "AND fee-adj OOS 0.04% > 0 AND IS avg R > 0"),
            "baseline_verified_trade_level": ok_all,
            "caveat": ("OOS dipakai untuk seleksi -> angka pemenang optimistis "
                       "(data-snooping); varian hasil tuning WAJIB forward "
                       "test sendiri sebelum dipakai."),
        },
        "results": results,
        "passing": passing,
    }
    fn = "param_grid_results.json"
    with open(os.path.join(HERE, fn), "w") as f:
        json.dump(out, f, indent=1)
    print("\n===== RINGKASAN =====")
    for key, s in results.items():
        o, mi = s["metrics_OOS_2025"], s["metrics_IS_2024"]
        print(f"{key:12s} {s['verdict']:5s} IS {mi['avg_R']} n={mi['trades']:4d} | "
              f"OOS {o['avg_R']} PF={o['profit_factor']} n={o['trades']:4d} "
              f"WR={o['win_rate']}% t={s['t_stat_OOS']} "
              f"fee04={s['fee_adjusted_OOS_0.04pct']['avg_R_adj']}")
    print("passing:", passing)
    print(f"[grid] total {time.time()-t0:.0f}s; hasil di {fn}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
