#!/usr/bin/env python3
"""Sensitivitas timeout — lanjutan backtest T2-5 (BUKAN backtest baru).

Latar (Melatix, 29 Nov 2026 07:43 WIB): trade yang kena timeout 48 jam
ternyata hampir selalu sedang profit besar — khususnya B-5d (14/14 timeout
OOS positif, mean +5,80R, TP rata-rata 14,5R jauhnya). Pertanyaan: apakah
timeout fix 48 jam memadai, atau saat batas tercapai sebaiknya uji tren
saat itu (EMA dsb, sesuai metode entry masing-masing) lalu perpanjang
bila tren masih searah?

Uji (4 varian forward test saja: N-5b, N-5b+1H, B-5d, B-5d+1H):
  (a) FIX 48 jam — baseline dari fvg_results.json (TIDAK dihitung ulang
      untuk angka laporan) + dihitung ulang sekali untuk membuktikan
      perubahan engine tidak mengubah mode fixed (identitas trade-level).
  (b) FIX 72 jam.
  (c) FIX 7 hari (168 jam).
  (d) KONDISIONAL — aturan draf pra-daftar (jangan diubah di tengah jalan):
      saat posisi mencapai 48 jam sejak fill tanpa kena TP/SL:
        1. Profit gate: R berjalan (close candle saat itu) > 0, bila tidak
           -> tutup di harga pasar.
        2. Tren masih searah:
           - Narrow: bias 4H masih searah (definisi compute_bias4h, sama
             seperti arm luas — lihat catatan di bawah) DAN close 15M
             terakhir di sisi benar EMA21-15M.
           - Broad: bias 4H masih searah DAN close di sisi benar swept
             level (long: di atas sweep low; short: di bawah sweep high).
      Bila keduanya lolos -> perpanjang 24 jam. Cek ulang tiap 24 jam;
      MAKSIMAL 2 perpanjangan (total maks 96 jam). Setelah itu force close
      apa pun kondisinya. TP/SL tetap aktif selama perpanjangan.
      Semua input cek berasal dari candle yang SUDAH close + state
      as-of-close (A-T1) — tanpa lookahead.

HANYA aturan timeout yang diubah. Entry/SL/TP/fill window dan semua
aturan lain TETAP seperti backtest asli (REPORT.md / fvg_results.json):
engine dipakai dengan default-nya (FILL_WINDOW=4 candle = 1 jam), sehingga
angka baseline (a) cocok dengan fvg_results.json dan perbandingan antar
arm bersih. (Forward test live memakai fill window 4 jam hasil
sensitivitas terpisah — pertanyaan timeout di atas konfigurasi 4 jam itu
adalah sensitivitas lanjutan yang berbeda, bila diperlukan nanti.)

CATATAN definisi bias untuk narrow: entry arm sempit TIDAK memakai bias
4H; "definisi sama seperti entry" pada draf ditafsirkan sebagai definisi
bias 4H satu-satunya di codebase (compute_bias4h: HH+HL = long, LH+LL =
short, selain itu None -> tren gagal). Ini judgment call — dicatat di sini
dan di SENSITIVITY-TIMEOUT.md, bukan disembunyikan.
"""
import json
import os
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fvg_engine as E
import fvg_runner as FR

TAGS = ["N-5b", "N-5b+1H", "B-5d", "B-5d+1H"]
ARMS = ["fix48", "fix72", "fix168", "cond"]
BASELINE_FILE = os.path.join(HERE, "fvg_results.json")
MS_H = 3600000


def trade_key(t):
    return (t["symbol"], t["entry_ts"], t["direction"])


def trade_tuple(t):
    return (t["symbol"], t["entry_ts"], t["direction"], t["outcome_R"],
            t["reason"], t["exit_ts"])


def ex_top10_avg_R(trades):
    """Avg R OOS tanpa 10 trade terbesar (robustness, pola fill-window)."""
    oos = [t for t in trades if t["period"] == "OOS"]
    if len(oos) <= 10:
        return None
    s = sorted(oos, key=lambda t: t["outcome_R"], reverse=True)[10:]
    return round(sum(t["outcome_R"] for t in s) / len(s), 3)


def paired(base_trades, arm_trades):
    """Perbandingan paired trade-per-trade vs baseline (kunci sama)."""
    b = {trade_key(t): t for t in base_trades}
    a = {trade_key(t): t for t in arm_trades}
    common = set(b) & set(a)
    d_common = round(sum(a[k]["outcome_R"] - b[k]["outcome_R"]
                         for k in common), 2)
    uniq_arm = [a[k] for k in set(a) - set(b)]
    uniq_base = [b[k] for k in set(b) - set(a)]
    # nasib trade timeout baseline di arm ini
    base_to = [t for t in base_trades if t["reason"] == "timeout"]
    to_fate = []
    for t in base_to:
        k = trade_key(t)
        if k in a:
            to_fate.append({
                "symbol": t["symbol"], "direction": t["direction"],
                "entry_ts": t["entry_ts"],
                "baseline_R_at_timeout": t["outcome_R"],
                "arm_reason": a[k]["reason"],
                "arm_R": a[k]["outcome_R"],
                "arm_hold_hours": a[k]["hold_hours"],
                "arm_extensions": a[k].get("extensions", 0),
                "r_at_first_check": a[k].get("r_at_first_check"),
            })
        else:
            to_fate.append({
                "symbol": t["symbol"], "direction": t["direction"],
                "entry_ts": t["entry_ts"],
                "baseline_R_at_timeout": t["outcome_R"],
                "arm_reason": "absent",
                "arm_R": None, "arm_hold_hours": None,
                "arm_extensions": None, "r_at_first_check": None,
            })
    return {
        "n_common": len(common),
        "delta_total_R_common": d_common,
        "n_unique_arm": len(uniq_arm),
        "unique_arm_avg_R": (round(sum(t["outcome_R"] for t in uniq_arm)
                                   / len(uniq_arm), 3) if uniq_arm else None),
        "unique_arm_total_R": round(sum(t["outcome_R"] for t in uniq_arm), 2),
        "n_unique_baseline": len(uniq_base),
        "unique_baseline_avg_R": (round(sum(t["outcome_R"] for t in uniq_base)
                                        / len(uniq_base), 3)
                                  if uniq_base else None),
        "unique_baseline_total_R": round(
            sum(t["outcome_R"] for t in uniq_base), 2),
        "baseline_timeout_fate": to_fate,
    }


def extended_stats(trades):
    """Statistik trade yang diperpanjang (hanya bermakna untuk arm cond)."""
    ext = [t for t in trades if t.get("extensions", 0) > 0]
    checks = [t for t in trades if t.get("r_at_first_check") is not None]
    fails = Counter(t.get("timeout_fail") for t in trades
                    if t["reason"] == "timeout" and t.get("timeout_fail"))
    out = {
        "n_checked_48h": len(checks),
        "n_extended": len(ext),
        "extended_final_reason": dict(Counter(t["reason"] for t in ext)),
        "extended_R_at_first_check_mean": (
            round(sum(t["r_at_first_check"] for t in ext) / len(ext), 2)
            if ext else None),
        "extended_R_at_first_check_median": (
            round(sorted(t["r_at_first_check"] for t in ext)[len(ext) // 2], 2)
            if ext else None),
        "extended_final_R_mean": (
            round(sum(t["outcome_R"] for t in ext) / len(ext), 2)
            if ext else None),
        "extended_final_R_total": round(
            sum(t["outcome_R"] for t in ext), 2) if ext else 0.0,
        "extended_1x": sum(1 for t in ext if t["extensions"] == 1),
        "extended_2x": sum(1 for t in ext if t["extensions"] == 2),
        "timeout_fail_breakdown": dict(fails),
    }
    return out


def verdict(s):
    return "LOLOS" if FR.passes_target(s) else "GAGAL"


def main():
    with open(BASELINE_FILE) as f:
        base = json.load(f)
    results = {}
    # --- baseline fix48: salin dari JSON, verifikasi vs REPORT.md
    expect = {"N-5b": (0.123, 1.179, 328, 19),
              "N-5b+1H": (0.127, 1.186, 210, 12),
              "B-5d": (0.516, 1.673, 833, 14),
              "B-5d+1H": (0.440, 1.590, 189, 2)}
    for tag, (ar, pf, n, nto) in expect.items():
        o = base[tag]["metrics_OOS_2025"]
        nto_real = base[tag]["exit_reasons_OOS"].get("timeout", 0)
        assert abs(o["avg_R"] - ar) < 0.002 and abs(o["profit_factor"] - pf) < 0.002 \
            and o["trades"] == n and nto_real == nto, \
            f"baseline {tag} tidak cocok: {o} timeout={nto_real}"
    print("[sens] baseline fix48 terverifikasi vs REPORT.md", flush=True)
    for tag in TAGS:
        s = base[tag]
        results[f"{tag}@fix48"] = {
            "tag": tag, "arm": "fix48", "timeout_rule": "fix 48 jam",
            "source": "fvg_results.json (baseline, tidak dihitung ulang)",
            "summary": {k: v for k, v in s.items() if k != "trades"},
            "verdict": verdict(s),
            "ex_top10_avg_R_OOS": ex_top10_avg_R(s["trades"]),
            "trades": s["trades"],
            "paired_vs_baseline": None,
            "extended_stats": extended_stats(s["trades"]),
        }

    print("[sens] loading precompute...", flush=True)
    t0 = time.time()
    pre, missing = E.load_all()
    timeline = E.build_timeline(pre)
    print(f"[sens] precompute {time.time()-t0:.0f}s; timeline "
          f"{len(timeline)} langkah", flush=True)
    if missing:
        print(f"[sens] NOTE missing: {missing}", flush=True)

    combos = {c["tag"]: c for c in E.COMBOS}

    def run_arm(arm_label, timeout_ms, mode):
        E.TIMEOUT_MS = timeout_ms
        E.TIMEOUT_MODE = mode
        assert E.TIMEOUT_MS == timeout_ms and E.TIMEOUT_MODE == mode
        for tag in TAGS:
            t1 = time.time()
            res = E.run_combo(pre, timeline, combos[tag])
            s = FR.summarize(tag, combos[tag], res)
            s["trades"] = res["trades"]
            key = f"{tag}@{arm_label}"
            results[key] = {
                "tag": tag, "arm": arm_label,
                "timeout_rule": {
                    "fix48": "fix 48 jam (hitung ulang)",
                    "fix72": "fix 72 jam",
                    "fix168": "fix 7 hari (168 jam)",
                    "cond": ("kondisional: cek 48 jam (profit gate R>0 + "
                             "tren searah) -> +24 jam, maks 2x (96 jam)"),
                }[arm_label],
                "source": f"sensitivity_timeout.py (TIMEOUT_MS={timeout_ms}, "
                          f"TIMEOUT_MODE={mode})",
                "summary": {k: v for k, v in s.items() if k != "trades"},
                "verdict": verdict(s),
                "ex_top10_avg_R_OOS": ex_top10_avg_R(res["trades"]),
                "trades": res["trades"],
                "paired_vs_baseline": paired(base[tag]["trades"],
                                             res["trades"]),
                "extended_stats": extended_stats(res["trades"]),
            }
            o, mi = s["metrics_OOS_2025"], s["metrics_IS_2024"]
            es = results[key]["extended_stats"]
            print(f"[{key}] {time.time()-t1:.0f}s IS avgR={mi['avg_R']} "
                  f"n={mi['trades']} | OOS avgR={o['avg_R']} PF={o['profit_factor']} "
                  f"n={o['trades']} WR={o['win_rate']}% t={s['t_stat_OOS']} "
                  f"fee04={s['fee_adjusted_OOS_0.04pct']['avg_R_adj']} "
                  f"MDD={o['max_drawdown_R']}R timeout_OOS="
                  f"{s['exit_reasons_OOS'].get('timeout', 0)} "
                  f"checked={es['n_checked_48h']} ext={es['n_extended']}",
                  flush=True)

    # --- (a) hitung ulang fix48: identitas trade-level vs baseline
    run_arm("fix48", 48 * MS_H, "fixed")
    for tag in TAGS:
        bt = sorted(trade_tuple(t) for t in base[tag]["trades"])
        rt = sorted(trade_tuple(t) for t in
                    results[f"{tag}@fix48"]["trades"])
        assert bt == rt, f"fix48 hitung ulang {tag} BEDA dari baseline!"
        # ganti sumber fix48 hitung-ulang dengan baseline JSON (angka sama)
        results[f"{tag}@fix48"]["source"] = (
            "fvg_results.json (baseline); hitung ulang fix48 via engine "
            "baru terverifikasi IDENTIK trade-level")
    print("[sens] fix48 hitung ulang IDENTIK trade-level vs baseline "
          "(4/4 varian)", flush=True)

    # --- (b)(c)(d)
    run_arm("fix72", 72 * MS_H, "fixed")
    run_arm("fix168", 168 * MS_H, "fixed")
    run_arm("cond", 48 * MS_H, "conditional")

    E.TIMEOUT_MS = 48 * MS_H
    E.TIMEOUT_MODE = "fixed"
    out = {
        "meta": {
            "task": ("sensitivitas timeout T2-5: fix 48 jam (baseline) vs "
                     "fix 72 jam vs fix 7 hari vs kondisional"),
            "combos": TAGS,
            "arms": ARMS,
            "note": ("Hanya aturan timeout yang diubah. Entry/SL/TP/fill "
                     "window (default engine 4 candle = 1 jam) dan semua "
                     "aturan lain identik dengan backtest 12 kombinasi "
                     "(REPORT.md). Baseline fix48 disalin dari "
                     "fvg_results.json + terverifikasi identik trade-level "
                     "saat dihitung ulang dengan engine baru."),
            "conditional_rule": (
                "Saat 48 jam sejak fill tanpa TP/SL: (1) profit gate R "
                "berjalan > 0 (close candle saat itu), bila tidak tutup di "
                "harga pasar; (2) tren masih searah — narrow: bias 4H "
                "(compute_bias4h) searah + close 15M di sisi benar "
                "EMA21-15M; broad: bias 4H searah + close di sisi benar "
                "swept level. Lolos -> +24 jam, cek ulang, maks 2x (96 "
                "jam). TP/SL tetap aktif selama perpanjangan."),
            "bias_narrow_interpretation": (
                "Entry narrow tidak memakai bias 4H; draf 'definisi sama "
                "seperti entry' ditafsirkan sebagai compute_bias4h (satu-"
                "satunya definisi bias di codebase). Judgment call."),
            "target": ("OOS avg R >= +0.10 AND OOS PF >= 1.2 AND OOS n >= 30 "
                       "AND fee-adj OOS 0.04% > 0 AND IS avg R > 0"),
            "caveat": ("Aturan kondisional dirancang SETELAH melihat pola "
                       "di data OOS (semua timeout B-5d sedang profit) -> "
                       "angka OOS arm kondisional optimistis (adaptive "
                       "overfitting); backtest ini hanya menyatakan ide "
                       "layak/tidak layak di-forward-test, bukan bukti."),
        },
        "results": results,
    }
    with open(os.path.join(HERE, "sensitivity_timeout.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("\n===== RINGKASAN per kombinasi x arm (OOS) =====")
    for tag in TAGS:
        for arm in ARMS:
            r = results[f"{tag}@{arm}"]
            s = r["summary"]
            o, mi = s["metrics_OOS_2025"], s["metrics_IS_2024"]
            es = r["extended_stats"]
            print(f"{tag:8s}@{arm:6s} {r['verdict']:5s} IS avgR={mi['avg_R']} "
                  f"n={mi['trades']:4d} | OOS avgR={o['avg_R']} PF={o['profit_factor']} "
                  f"n={o['trades']:4d} WR={o['win_rate']}% t={s['t_stat_OOS']} "
                  f"fee04={s['fee_adjusted_OOS_0.04pct']['avg_R_adj']} "
                  f"MDD={o['max_drawdown_R']}R to={s['exit_reasons_OOS'].get('timeout', 0)} "
                  f"checked={es['n_checked_48h']} ext={es['n_extended']} "
                  f"exTop10={r['ex_top10_avg_R_OOS']}")
    print(f"[sens] total {time.time()-t0:.0f}s; hasil di "
          "sensitivity_timeout.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
