#!/usr/bin/env python3
"""Addendum kajian test MK #2 — Grid C (entry 1H EMA34/EMA30) + Grid D
(filter EMA100). Backtest ONLY — no scanner/ledger/cron/Space changes.

Setup IDENTIK dengan kajian_test2_backtest.py Grid B: data Binance UM
Jan-Okt 2025 (15 simbol, 304 hari), screening harian top-3 gainers (long) /
bottom-3 losers (short) + quote volume 24j > $5M, entry vol=mult 1.5x-prev +
avoid=on, TP1 2R, timeout 48 jam (192 candle 15M), exit di candle 15M,
SL menang bila seri, satu posisi per simbol. Buffer SL TIDAK dipakai.

Grid C/D di addendum ini BERBEDA dari Grid C (SL buffer) dan Grid D (cap
max-open) di kajian utama — penamaan C/D mengikuti perintah addendum.

Reproduksi baseline Grid B dulu (B1, B5); STOP bila mismatch di luar
toleransi +-0,01R / +-2% trade.
"""
import json
import math
import os
import statistics
import sys
from datetime import datetime, timezone

WORKDIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, WORKDIR)
import kajian_test2_backtest as K
import mk_rules as R
import backtest as B
import screened_backtest as SB


def mdd_chrono(trades):
    """Max drawdown kronologis: urutkan trade by exit_ts, kurva ekuitas
    kumulatif R, peak-to-trough. (B.metrics memakai urutan list = per-simbol,
    BUKAN kronologis — itu yang membuat angka terbitan 96R.)"""
    ordered = sorted(trades, key=lambda t: (t["exit_ts"], t["entry_ts"]))
    eq, peak, mdd = 0.0, 0.0, 0.0
    for t in ordered:
        eq += t["outcome_R"]
        peak = max(peak, eq)
        mdd = max(mdd, peak - eq)
    return round(mdd, 2)


def summarize_chrono(trades, events_n=None):
    """K.summarize tapi MDD diganti kronologis; MDD grouped disimpan juga."""
    res = K.summarize(trades, events_n=events_n)
    res["max_drawdown_R_grouped"] = res.get("max_drawdown_R")
    res["max_drawdown_R"] = mdd_chrono(trades)
    res["max_drawdown_R_chrono"] = res["max_drawdown_R"]
    return res


def diff_test(a, b):
    """Uji selisih avg R dua varian (SE gabungan, seperti diminta tugas).
    Mengembalikan dict diff / se_diff / z. Catatan: varian berbagi event yang
    sama sebagian, jadi SE gabungan adalah aproksimasi (bukan sampel
    independen); paired diff dihitung terpisah sebagai pembanding."""
    if a.get("avg_R") is None or b.get("avg_R") is None:
        return {"diff_R": None, "se_diff": None, "z": None}
    se_a = a.get("se_avg_R") or 0.0
    se_b = b.get("se_avg_R") or 0.0
    diff = round(a["avg_R"] - b["avg_R"], 3)
    se = round(math.sqrt(se_a ** 2 + se_b ** 2), 4)
    z = round(diff / se, 2) if se else None
    return {"diff_R": diff, "se_diff": se, "z": z}


def paired_diff(trades_a, trades_b):
    """Selisih berpasangan pada trade yang sama (symbol, entry_ts, direction)
    di kedua varian. Lebih tepat untuk varian filter (subset dari base)."""
    def key(t):
        return (t["symbol"], t["entry_ts"], t["direction"])
    ma = {key(t): t for t in trades_a}
    mb = {key(t): t for t in trades_b}
    common = set(ma) & set(mb)
    if len(common) < 2:
        return {"paired_n": len(common), "paired_mean_diff_R": None,
                "paired_se": None, "paired_z": None}
    diffs = [ma[k]["outcome_R"] - mb[k]["outcome_R"] for k in common]
    mean = statistics.mean(diffs)
    se = statistics.stdev(diffs) / math.sqrt(len(diffs)) if len(diffs) > 1 else 0.0
    return {"paired_n": len(common),
            "paired_mean_diff_R": round(mean, 4),
            "paired_se": round(se, 4),
            "paired_z": round(mean / se, 2) if se else None}


def main():
    print("[addendum] loading klines with quote volume...")
    data, stats = {}, {}
    for sym in B.SYMBOLS:
        data[sym] = SB.load_symbol_qv(sym)
        stats[sym] = SB.daily_stats(data[sym])
    dates = sorted({d for s in stats.values() for d in s})
    n_days = len(dates)
    print(f"[addendum] {n_days} days ({dates[0]}..{dates[-1]}), "
          f"{len(B.SYMBOLS)} symbols")

    allowed = {}
    for d in dates:
        ranked = sorted(
            [(stats[s][d]["chg_pct"], s) for s in B.SYMBOLS if d in stats[s]],
            reverse=True)
        top3 = {s for _, s in ranked[:3]}
        bot3 = {s for _, s in ranked[-3:]}
        for s in B.SYMBOLS:
            vol_ok = d in stats[s] and stats[s][d]["qv"] > 5_000_000
            allowed[(s, d)] = {"long": vol_ok and s in top3,
                               "short": vol_ok and s in bot3}

    # ------------------------------------------------ 1H events (Grid B + EMA34/30 + EMA100 flags)
    print("[addendum] building 1H events (ema21/ema34/ema30 + f4h100/f1d100)...")
    events1h = {}
    for sym in B.SYMBOLS:
        candles = data[sym]
        ts15_index = {c["ts"]: idx for idx, c in enumerate(candles)}
        h1 = R.resample_1h(candles)
        closes1h = [c["c"] for c in h1]
        ema21_1h = R.ema(closes1h, 21)
        ema34_1h = R.ema(closes1h, 34)
        ema30_1h = R.ema(closes1h, 30)
        atr14_1h = R.atr(h1)
        h4 = K.resample_4h(candles)
        h4e50 = R.ema([c["c"] for c in h4], 50)
        h4e12 = R.ema([c["c"] for c in h4], 12)
        h4e100 = R.ema([c["c"] for c in h4], 100)
        d1 = K.resample_1d(candles)
        d1e50 = R.ema([c["c"] for c in d1], 50)
        d1e100 = R.ema([c["c"] for c in d1], 100)
        map4h = K.map_last_closed(h1, 3600000, h4, 14400000)
        map1d = K.map_last_closed(h1, 3600000, d1, 86400000)
        per_ema = {"ema21": [], "ema34": [], "ema30": []}
        emas = {"ema21": ema21_1h, "ema34": ema34_1h, "ema30": ema30_1h}
        for k in range(21, len(h1)):
            d = datetime.fromtimestamp(h1[k]["ts"] / 1000,
                                       timezone.utc).date().isoformat()
            i15 = ts15_index[h1[k]["ts"] + 2700000]
            for direction in ("long", "short"):
                if not allowed[(sym, d)][direction]:
                    continue
                flags = {
                    "f4h50": K.flag_ok(h4, h4e50, map4h[k], direction),
                    "f4h12": K.flag_ok(h4, h4e12, map4h[k], direction),
                    "f4h100": K.flag_ok(h4, h4e100, map4h[k], direction),
                    "f1d50": K.flag_ok(d1, d1e50, map1d[k], direction),
                    "f1d100": K.flag_ok(d1, d1e100, map1d[k], direction),
                }
                for ema_name, ema_arr in emas.items():
                    ev = R.evaluate(h1, k, direction, ema_arr, atr14_1h,
                                    vol_mode="mult", avoid_on=True)
                    if not ev["passed"]:
                        continue
                    lv = R.compute_levels(h1, k, direction, ema_arr)
                    per_ema[ema_name].append({
                        "symbol": sym, "i": i15, "direction": direction,
                        "entry": lv["entry"], "sl": lv["sl"], "tp1": lv["tp1"],
                        "risk": lv["risk"], "atr": atr14_1h[k],
                        "k_1h": k, **flags})
        events1h[sym] = per_ema
        print(f"  {sym}: 1H events ema21={len(per_ema['ema21'])} "
              f"ema34={len(per_ema['ema34'])} ema30={len(per_ema['ema30'])}")

    def run_variant(ema_name, filt, label):
        evs = {s: [e for e in events1h[s][ema_name] if filt(e)] for s in B.SYMBOLS}
        tr = K.simulate_all(evs, data)
        n_ev = sum(len(v) for v in evs.values())
        res = summarize_chrono(tr, events_n=n_ev)
        res["events_per_day"] = round(n_ev / n_days, 2)
        res["trades_per_day"] = round(res["trades"] / n_days, 2)
        # proyeksi live 5 hari (metode kajian §5.2: kalibrasi 3,5x; bersih -12,5%)
        gross5 = res["trades_per_day"] * 3.5 * 5
        net5 = gross5 * 0.875
        res["proj_closed_5d_gross"] = round(gross5, 1)
        res["proj_closed_5d_net"] = round(net5, 1)
        res["proj_ci95_halfwidth_5d"] = round(2.88 / math.sqrt(net5), 2) if net5 > 0 else None
        print(f"  {label}: {n_ev} events ({res['events_per_day']}/hari), "
              f"{res['trades']} trades ({res['trades_per_day']}/hari), win "
              f"{res['win_rate']}%, avg {res['avg_R']}R (SE {res['se_avg_R']}, "
              f"z {res['z_vs_zero']}), PF {res['profit_factor']}, "
              f"MDD_chrono {res['max_drawdown_R']}R "
              f"(grouped {res['max_drawdown_R_grouped']}R), "
              f"total {res['total_R']}R, hold {res['hold_hours_mean']}h, "
              f"fee002 {res['fee_002_avg_R']}R, proj5d_net ~{res['proj_closed_5d_net']}")
        return res, tr

    results = {"window": "2025-01-01..2025-10-31", "days": n_days,
               "symbols": B.SYMBOLS,
               "setup": "Grid B kajian (screening top-3/bottom-3 + qv>$5M; "
                        "entry vol=mult avoid=on; TP1 2R; timeout 48h; "
                        "SL wins ties; one position per symbol). "
                        "MDD di sini KRONOLOGIS (urut exit_ts). "
                        "Grid C/D addendum BERBEDA dari Grid C (buffer) / "
                        "Grid D (cap) kajian utama.",
               "reproduction": {}, "grid_C": {}, "grid_D": {}}
    trades_by_key = {}

    # ================================================= REPRODUKSI B1, B5
    print("[addendum] REPRODUKSI baseline Grid B...")
    expected = {
        "B1_EMA21_no-filter": {"trades": 718, "avg_R": 0.211},
        "B5_EMA21_4H-EMA50_AND_1D-EMA50": {"trades": 196, "avg_R": 0.087},
    }
    repro = {
        "B1_EMA21_no-filter": ("ema21", lambda e: True),
        "B5_EMA21_4H-EMA50_AND_1D-EMA50": (
            "ema21", lambda e: e["f4h50"] is True and e["f1d50"] is True),
    }
    ok_all = True
    for name, (ema_name, filt) in repro.items():
        res, tr = run_variant(ema_name, filt, f"[repro] {name}")
        exp = expected[name]
        ok = (abs(res["trades"] - exp["trades"]) <= max(2, 0.02 * exp["trades"])
              and abs(res["avg_R"] - exp["avg_R"]) <= 0.01)
        results["reproduction"][name] = {
            "expected": exp,
            "got": {"trades": res["trades"], "avg_R": res["avg_R"]},
            "match": ok}
        trades_by_key[name] = tr
        print(f"  [check] {name}: expected {exp['trades']} trades / "
              f"{exp['avg_R']}R, got {res['trades']} / {res['avg_R']}R "
              f"-> {'MATCH' if ok else 'MISMATCH'}")
        ok_all = ok_all and ok
    if not ok_all:
        print("[addendum] REPRODUKSI GAGAL — STOP, grid baru tidak dijalankan.")
        out_path = os.path.join(WORKDIR, "addendum_ema34_ema100_results.json")
        with open(out_path, "w") as f:
            json.dump(results, f, indent=1)
        return 1

    b1_res = None
    b5_res = None
    # ambil B1/B5 dari hasil repro untuk perbandingan (tulis ulang ringkas)
    # (nilai lengkap ada di reproduction di atas + trades_by_key)
    # Jalankan ulang ringkas via run_variant agar res lengkap tersimpan:
    b1_res, b1_tr = run_variant("ema21", lambda e: True, "B1_ref")
    b5_res, b5_tr = run_variant(
        "ema21", lambda e: e["f4h50"] is True and e["f1d50"] is True, "B5_ref")
    results["baseline_B1"] = b1_res
    results["baseline_B5"] = b5_res
    trades_by_key["B1"] = b1_tr
    trades_by_key["B5"] = b5_tr

    # ================================================= GRID C — entry EMA34/30
    print("[addendum] GRID C — entry 1H EMA34 / EMA30...")
    variants_C = {
        "C1_EMA34_no-filter": ("ema34", lambda e: True),
        "C2_EMA34_4H-EMA50": ("ema34", lambda e: e["f4h50"] is True),
        "C3_EMA34_4H-EMA12": ("ema34", lambda e: e["f4h12"] is True),
        "C4_EMA34_4H-EMA50_AND_1D-EMA50": (
            "ema34", lambda e: e["f4h50"] is True and e["f1d50"] is True),
        "C5_EMA34_4H-EMA100_AND_1D-EMA100": (
            "ema34", lambda e: e["f4h100"] is True and e["f1d100"] is True),
        "C6_EMA30_no-filter": ("ema30", lambda e: True),
    }
    for name, (ema_name, filt) in variants_C.items():
        res, tr = run_variant(ema_name, filt, name)
        res["vs_B1_combinedSE"] = diff_test(res, b1_res)
        res["vs_B5_combinedSE"] = diff_test(res, b5_res)
        res["vs_B1_paired"] = paired_diff(tr, b1_tr)
        # counterfactual: event yang diblokir filter (vs unfiltered entry sama)
        if "no-filter" not in name:
            base_evs = {s: [e for e in events1h[s][ema_name]] for s in B.SYMBOLS}
            blocked = {s: [e for e in base_evs[s] if not filt(e)] for s in B.SYMBOLS}
            res["blocked_counterfactual"] = K.counterfactual(blocked, data)
        results["grid_C"][name] = res
        trades_by_key[name] = tr

    # ================================================= GRID D — filter EMA100
    print("[addendum] GRID D — filter EMA100 pada entry EMA21...")
    variants_D = {
        "D1_EMA21_4H-EMA100": ("ema21", lambda e: e["f4h100"] is True),
        "D2_EMA21_4H-EMA50_AND_1D-EMA100": (
            "ema21", lambda e: e["f4h50"] is True and e["f1d100"] is True),
        "D3_EMA21_4H-EMA100_AND_1D-EMA50": (
            "ema21", lambda e: e["f4h100"] is True and e["f1d50"] is True),
        "D4_EMA21_4H-EMA100_AND_1D-EMA100": (
            "ema21", lambda e: e["f4h100"] is True and e["f1d100"] is True),
    }
    for name, (ema_name, filt) in variants_D.items():
        res, tr = run_variant(ema_name, filt, name)
        res["vs_B1_combinedSE"] = diff_test(res, b1_res)
        res["vs_B5_combinedSE"] = diff_test(res, b5_res)
        res["vs_B1_paired"] = paired_diff(tr, b1_tr)
        res["vs_B5_paired"] = paired_diff(tr, b5_tr)
        blocked = {s: [e for e in events1h[s][ema_name] if not filt(e)]
                   for s in B.SYMBOLS}
        res["blocked_counterfactual"] = K.counterfactual(blocked, data)
        results["grid_D"][name] = res
        trades_by_key[name] = tr

    out_path = os.path.join(WORKDIR, "addendum_ema34_ema100_results.json")
    with open(out_path, "w") as f:
        json.dump(results, f, indent=1)
    print(f"[addendum] results saved to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
