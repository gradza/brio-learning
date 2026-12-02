#!/usr/bin/env python3
"""Backtest varian exit berbasis tren untuk MK-Method #1 (15M EMA21).

Tindak lanjut perintah Melatix 24 Nov 2026 14:34 WIB: exit sebaiknya berbasis
tren (close saat harga balik arah), bukan RR tetap (TP 2R). Latar:
ANALISIS-SL-REVERSAL.md — ~50% trade yang kena SL sempat close kembali
menembus EMA21 sebelum SL kena.

Setup apel-ke-apel dengan screened_backtest.py / sl_variants_backtest.py:
  - Screening top-3 gainers (long) / bottom-3 losers (short) harian + vol 24j > $5M
  - vol=mult 1,5x-prev, avoid=on; jendela Jan-Okt 2025, 15 simbol
  - Entry di close candle sinyal; timeout 48j (192 candle); SL menang tie-break;
    satu posisi per simbol.

Varian (SL tetap sebagai pengaman katastrofe):
  A1: SL EMA21-0.5ATR + exit close menembus EMA21, tanpa TP tetap
  A2: SL baseline      + exit close menembus EMA21, tanpa TP tetap
  B:  SL EMA21-0.5ATR + exit sinyal berlawanan (mk_rules evaluate saja,
       tanpa screening), tanpa TP tetap
  Bs: SL EMA21-0.5ATR + exit sinyal berlawanan (screened, seperti sinyal
       entry biasa), tanpa TP tetap  [bonus — membedakan definisi "sinyal"]
  C:  SL EMA21-0.5ATR + exit mana dulu: close menembus EMA21 ATAU TP 2R

Urutan cek per candle (j > entry): SL intra-candle dulu (SL menang seri,
konsisten dengan konvensi sebelumnya), lalu TP intra-candle (hanya varian C),
lalu reversal berbasis close candle itu (menembus EMA21 / sinyal berlawanan).
Exit reversal di harga close candle itu.

Cek konsistensi: baseline #1 harus mereproduksi screened avoid=on
(3845 trade, win 38,73%, avg +0,162R, PF 1,264, MDD ~96R) dan
SL-0.5ATR TP2R (2941 trade, win 43,3%, avg +0,292R, PF 1,516, MDD 68,7R).
Bila tidak cocok, STOP — jangan percaya varian barunya.
"""
import json
import os
import sys
from datetime import datetime, timezone

MK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(MK))
import mk_rules as R
import backtest as B
import screened_backtest as SB
import sl_variants_backtest as SVB

WORKDIR = MK
MAX_HOLD = 192  # 48h of 15m candles


def simulate_exit(events, candles, ema21, tp_mult=None,
                  exit_mode="ema21", opp_set=None):
    """Trade simulation dengan exit berbasis tren.

    events: dicts {i, direction, entry, sl, risk, symbol}.
    exit_mode: 'ema21' | 'oppsig' | 'ema21_or_tp'.
    opp_set: set of (i, direction) — candle i membawa sinyal berlawanan
    yang qualified (dipakai hanya untuk exit_mode 'oppsig').
    SL selalu aktif; SL menang bila kena di candle yang sama dengan TP /
    reversal (SL dicek dulu, intra-candle; reversal berbasis close).
    """
    trades = []
    last_exit_idx = -1
    for ev in events:
        i = ev["i"]
        if i <= last_exit_idx:
            continue
        if i + MAX_HOLD >= len(candles):
            continue
        entry, sl, risk = ev["entry"], ev["sl"], ev["risk"]
        direction = ev["direction"]
        tp = None
        if tp_mult is not None:
            tp = (entry + tp_mult * risk if direction == "long"
                  else entry - tp_mult * risk)
        outcome, reason, exit_idx, exit_price = None, None, None, None
        for j in range(i + 1, i + MAX_HOLD + 1):
            c = candles[j]
            # 1. SL intra-candle (menang seri)
            if direction == "long":
                sl_hit = c["l"] <= sl
                tp_hit = tp is not None and c["h"] >= tp
            else:
                sl_hit = c["h"] >= sl
                tp_hit = tp is not None and c["l"] <= tp
            if sl_hit:
                outcome, reason = -1.0, "sl"
                exit_idx, exit_price = j, sl
                break
            # 2. TP intra-candle (hanya varian C)
            if tp_hit:
                outcome, reason = tp_mult, "tp"
                exit_idx, exit_price = j, tp
                break
            # 3. Reversal berbasis close candle j
            if exit_mode in ("ema21", "ema21_or_tp"):
                e = ema21[j]
                crossed = (e is not None and
                           (c["c"] < e if direction == "long" else c["c"] > e))
                if crossed:
                    signed = ((c["c"] - entry) / risk if direction == "long"
                              else (entry - c["c"]) / risk)
                    outcome, reason = round(signed, 4), "reversal_ema21"
                    exit_idx, exit_price = j, c["c"]
                    break
            elif exit_mode == "oppsig":
                opp_dir = "short" if direction == "long" else "long"
                if opp_set is not None and (j, opp_dir) in opp_set:
                    signed = ((c["c"] - entry) / risk if direction == "long"
                              else (entry - c["c"]) / risk)
                    outcome, reason = round(signed, 4), "reversal_oppsig"
                    exit_idx, exit_price = j, c["c"]
                    break
        if outcome is None:
            c = candles[i + MAX_HOLD]
            exit_idx, exit_price = i + MAX_HOLD, c["c"]
            signed = ((c["c"] - entry) / risk if direction == "long"
                      else (entry - c["c"]) / risk)
            outcome, reason = round(signed, 4), "timeout_48h"
        last_exit_idx = exit_idx
        trades.append({"symbol": ev["symbol"], "direction": direction,
                       "entry_ts": candles[i]["ts"], "entry": entry,
                       "sl": sl, "tp": tp, "risk": risk,
                       "entry_i": i, "exit_i": exit_idx,
                       "exit_ts": candles[exit_idx]["ts"],
                       "exit_price": exit_price, "outcome_R": outcome,
                       "reason": reason})
    return trades


def reversal_diagnostics(trades, candles, sl_variant_for_cf):
    """Untuk trade yang keluar lewat reversal: (a) % yang setelah exit ternyata
    mencapai +2R / kena SL dalam sisa jendela 48 jam sejak entry (sentuhan,
    dihitung independen — keduanya bisa terjadi); (b) counterfactual: hasil
    seandainya trade itu DITAHAN dengan aturan TP2R + SL yang sama
    (SL menang seri, timeout 48 jam) — selisih (counterfactual − aktual)
    positif berarti exit reversal mengorbankan profit, negatif berarti
    exit reversal menyelamatkan kerugian.
    Jendela sentuhan: candle exit+1 .. min(entry+192, akhir data)."""
    rev = [t for t in trades if t["reason"].startswith("reversal")]
    if not rev:
        return {"n_reversal_exits": 0}
    hit_2r, hit_sl = 0, 0
    sacrificed, saved = [], []
    cf_diffs = []
    for t in rev:
        end = min(t["entry_i"] + MAX_HOLD, len(candles) - 1)
        tp2 = (t["entry"] + 2 * t["risk"] if t["direction"] == "long"
               else t["entry"] - 2 * t["risk"])
        touched_2r, touched_sl = False, False
        for j in range(t["exit_i"] + 1, end + 1):
            c = candles[j]
            if t["direction"] == "long":
                if c["h"] >= tp2:
                    touched_2r = True
                if c["l"] <= t["sl"]:
                    touched_sl = True
            else:
                if c["l"] <= tp2:
                    touched_2r = True
                if c["h"] >= t["sl"]:
                    touched_sl = True
            if touched_2r and touched_sl:
                break
        if touched_2r:
            hit_2r += 1
            sacrificed.append(round(2.0 - t["outcome_R"], 3))
        if touched_sl:
            hit_sl += 1
            saved.append(round(t["outcome_R"] + 1.0, 3))
        # counterfactual: tahan dengan TP2R + SL yang sama
        cf = SVB.simulate([{"symbol": t["symbol"], "i": t["entry_i"],
                            "direction": t["direction"],
                            "entry": t["entry"], "sl": t["sl"],
                            "risk": t["risk"]}], candles, 2.0)
        if cf:
            cf_diffs.append(round(cf[0]["outcome_R"] - t["outcome_R"], 3))
    n = len(rev)
    out = {
        "n_reversal_exits": n,
        "pct_reversal_exits": round(n / len(trades) * 100, 1),
        "mean_outcome_reversal_R": round(sum(t["outcome_R"] for t in rev) / n, 3),
        "later_hit_2R_count": hit_2r,
        "later_hit_2R_pct": round(hit_2r / n * 100, 1),
        "mean_sacrificed_R_if_hit_2R": (
            round(sum(sacrificed) / len(sacrificed), 3) if sacrificed else None),
        "later_hit_SL_count": hit_sl,
        "later_hit_SL_pct": round(hit_sl / n * 100, 1),
        "mean_saved_R_if_hit_SL": (
            round(sum(saved) / len(saved), 3) if saved else None),
    }
    if cf_diffs:
        out["counterfactual_mean_diff_R"] = round(sum(cf_diffs) / len(cf_diffs), 3)
        out["counterfactual_pct_costly"] = round(
            sum(1 for d in cf_diffs if d > 0) / len(cf_diffs) * 100, 1)
        out["counterfactual_pct_saving"] = round(
            sum(1 for d in cf_diffs if d < 0) / len(cf_diffs) * 100, 1)
        out["counterfactual_n"] = len(cf_diffs)
    return out


def robust_stats(trades):
    """Median + winsorized mean (clip [-1, +10]R) + konsentrasi total R
    pada 10 trade terbaik — untuk menilai apakah avg R didominasi outlier."""
    import statistics as _st
    outs = sorted(t["outcome_R"] for t in trades)
    if not outs:
        return {"median_R": None, "winsorized_mean_R_clip10": None,
                "top10_trades_share_pct_total_R": None}
    wins = [min(max(x, -1.0), 10.0) for x in outs]
    top10 = sum(outs[-10:])
    total = sum(outs)
    return {"median_R": round(_st.median(outs), 3),
            "winsorized_mean_R_clip10": round(sum(wins) / len(wins), 3),
            "top10_trades_share_pct_total_R": (
                round(top10 / total * 100, 1) if total else None)}


def main():
    print("[exit-variants] loading klines with quote volume...")
    data, stats = {}, {}
    for sym in B.SYMBOLS:
        data[sym] = SB.load_symbol_qv(sym)
        stats[sym] = SB.daily_stats(data[sym])
    dates = sorted({d for s in stats.values() for d in s})

    # daily screening (identical to screened_backtest.py)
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

    print("[exit-variants] generating signal events (vol=mult, avoid=on) + "
          "opposite-signal sets...")
    raw = {}       # sym -> screened events with entry/low/high/ema21/atr14
    ema21s = {}    # sym -> ema21 array (untuk cek reversal saat simulasi)
    opp_screened = {}  # sym -> set (i, direction) sinyal screened
    opp_eval = {}      # sym -> set (i, direction) sinyal evaluate saja
    for sym in B.SYMBOLS:
        candles = data[sym]
        closes = [c["c"] for c in candles]
        ema21 = R.ema(closes)
        atr14 = R.atr(candles)
        ema21s[sym] = ema21
        ev_list, scr, evl = [], set(), set()
        for i in range(21, len(candles)):
            d = datetime.fromtimestamp(candles[i]["ts"] / 1000,
                                       timezone.utc).date().isoformat()
            for direction in ("long", "short"):
                ev = R.evaluate(candles, i, direction, ema21, atr14,
                                vol_mode="mult", avoid_on=True)
                if not ev["passed"]:
                    continue
                evl.add((i, direction))
                if not allowed[(sym, d)][direction]:
                    continue
                scr.add((i, direction))
                ev_list.append({"symbol": sym, "i": i, "direction": direction,
                                "entry": candles[i]["c"],
                                "low": candles[i]["l"], "high": candles[i]["h"],
                                "ema21": ema21[i], "atr14": atr14[i]})
        raw[sym] = ev_list
        opp_screened[sym] = scr
        opp_eval[sym] = evl
        print(f"  {sym}: {len(ev_list)} screened events, "
              f"{len(evl)} evaluate-only signals")

    # ---- Step 1: consistency check ------------------------------------
    def build_events(sl_variant):
        out = {}
        for sym in B.SYMBOLS:
            lst = []
            for e in raw[sym]:
                sl = SVB.sl_price(e["direction"], sl_variant, e["entry"],
                                  e["low"], e["high"], e["ema21"], e["atr14"])
                risk = (e["entry"] - sl if e["direction"] == "long"
                        else sl - e["entry"])
                if risk <= 0 or risk / e["entry"] < 0.00001:
                    continue
                lst.append({"symbol": sym, "i": e["i"],
                            "direction": e["direction"], "entry": e["entry"],
                            "sl": sl, "risk": risk})
            out[sym] = lst
        return out

    def run_tp(sl_variant, tp_mult):
        evs = build_events(sl_variant)
        all_trades, per_symbol = [], {}
        for sym in B.SYMBOLS:
            tr = SVB.simulate(evs[sym], data[sym], tp_mult)
            per_symbol[sym] = len(tr)
            all_trades.extend(tr)
        m = B.metrics(all_trades)
        se, z, ci_lo, ci_hi = SVB.se_ci(all_trades)
        return all_trades, {**m, "se_avg_R": se, "z_vs_zero": z,
                            "ci95_lo": ci_lo, "ci95_hi": ci_hi,
                            **SVB.extra(all_trades),
                            "per_symbol_trades": per_symbol}

    print("[exit-variants] Step 1 — consistency check vs published baselines...")
    base_tr, base_m = run_tp("baseline", 2.0)
    sl05_tr, sl05_m = run_tp("ema21-0.5atr", 2.0)
    print(f"  BASE #1: {base_m['trades']} trades, win {base_m['win_rate']}%, "
          f"avg {base_m['avg_R']}R, PF {base_m['profit_factor']}, "
          f"MDD {base_m['max_drawdown_R']}R  (target 3845 / 38.73 / +0.162 / 1.264 / ~96)")
    print(f"  SL-0.5ATR TP2R: {sl05_m['trades']} trades, win {sl05_m['win_rate']}%, "
          f"avg {sl05_m['avg_R']}R, PF {sl05_m['profit_factor']}, "
          f"MDD {sl05_m['max_drawdown_R']}R  (target 2941 / 43.3 / +0.292 / 1.516 / 68.7)")
    ok1 = (base_m["trades"] == 3845 and abs(base_m["avg_R"] - 0.162) <= 0.002
           and abs(base_m["profit_factor"] - 1.264) <= 0.01
           and abs(base_m["max_drawdown_R"] - 96) <= 2)
    ok2 = (sl05_m["trades"] == 2941 and abs(sl05_m["avg_R"] - 0.292) <= 0.002
           and abs(sl05_m["profit_factor"] - 1.516) <= 0.01
           and abs(sl05_m["max_drawdown_R"] - 68.7) <= 2)
    print(f"  consistency: baseline {'OK' if ok1 else 'MISMATCH'}, "
          f"SL-0.5ATR {'OK' if ok2 else 'MISMATCH'}")
    if not (ok1 and ok2):
        print("[exit-variants] ABORT: baseline reproduction failed.")
        return 1

    # ---- Step 2: exit variants -----------------------------------------
    # (symbol, entry_ts) -> trade, untuk paired-diff antar varian
    variants = [
        # name, sl_variant, tp_mult, exit_mode, opp_kind
        ("A1 | SL=ema21-0.5atr | exit=EMA21-cross, no TP", "ema21-0.5atr", None, "ema21", None),
        ("A2 | SL=baseline | exit=EMA21-cross, no TP", "baseline", None, "ema21", None),
        ("B | SL=ema21-0.5atr | exit=opp-signal (evaluate-only), no TP", "ema21-0.5atr", None, "oppsig", "eval"),
        ("Bs | SL=ema21-0.5atr | exit=opp-signal (screened), no TP", "ema21-0.5atr", None, "oppsig", "screened"),
        ("C | SL=ema21-0.5atr | exit=EMA21-cross OR TP2R", "ema21-0.5atr", 2.0, "ema21_or_tp", None),
    ]
    results, trades_store = {}, {
        "base_baseline_tp2": base_tr, "base_sl05atr_tp2": sl05_tr}
    baselines = {"base": (base_tr, base_m), "sl05": (sl05_tr, sl05_m)}
    for name, sl_variant, tp_mult, exit_mode, opp_kind in variants:
        evs = build_events(sl_variant)
        all_trades, per_symbol = [], {}
        for sym in B.SYMBOLS:
            opp = None
            if opp_kind == "eval":
                opp = opp_eval[sym]
            elif opp_kind == "screened":
                opp = opp_screened[sym]
            tr = simulate_exit(evs[sym], data[sym], ema21s[sym],
                               tp_mult=tp_mult, exit_mode=exit_mode,
                               opp_set=opp)
            per_symbol[sym] = len(tr)
            all_trades.extend(tr)
        m = B.metrics(all_trades)
        se, z, ci_lo, ci_hi = SVB.se_ci(all_trades)
        # diagnostik reversal: gabungkan per simbol (butuh candles per simbol),
        # rata-rata berbobot jumlah trade per simbol
        per_sym_diag = []
        for sym in B.SYMBOLS:
            tr_sym = [t for t in all_trades if t["symbol"] == sym]
            per_sym_diag.append(
                reversal_diagnostics(tr_sym, data[sym], sl_variant))

        def _wavg(key, wkey):
            num, den = 0.0, 0
            for d in per_sym_diag:
                if d.get(key) is not None and d.get(wkey, 0):
                    num += d[key] * d[wkey]
                    den += d[wkey]
            return round(num / den, 3) if den else None

        n_rev = sum(d["n_reversal_exits"] for d in per_sym_diag)
        rev_trades = [t for t in all_trades if t["reason"].startswith("reversal")]
        diag_all = {"n_reversal_exits": n_rev,
                    "later_hit_2R_count": sum(d["later_hit_2R_count"] for d in per_sym_diag),
                    "later_hit_SL_count": sum(d["later_hit_SL_count"] for d in per_sym_diag)}
        if n_rev:
            diag_all["pct_reversal_exits"] = round(n_rev / len(all_trades) * 100, 1)
            diag_all["mean_outcome_reversal_R"] = round(
                sum(t["outcome_R"] for t in rev_trades) / n_rev, 3)
            diag_all["later_hit_2R_pct"] = round(
                diag_all["later_hit_2R_count"] / n_rev * 100, 1)
            diag_all["later_hit_SL_pct"] = round(
                diag_all["later_hit_SL_count"] / n_rev * 100, 1)
            diag_all["mean_sacrificed_R_if_hit_2R"] = _wavg(
                "mean_sacrificed_R_if_hit_2R", "later_hit_2R_count")
            diag_all["mean_saved_R_if_hit_SL"] = _wavg(
                "mean_saved_R_if_hit_SL", "later_hit_SL_count")
            diag_all["counterfactual_mean_diff_R"] = _wavg(
                "counterfactual_mean_diff_R", "counterfactual_n")
            diag_all["counterfactual_pct_costly"] = _wavg(
                "counterfactual_pct_costly", "counterfactual_n")
            diag_all["counterfactual_pct_saving"] = _wavg(
                "counterfactual_pct_saving", "counterfactual_n")
            diag_all["counterfactual_n"] = sum(
                d.get("counterfactual_n", 0) for d in per_sym_diag)
        # ketahanan terhadap outlier: median + winsorized mean + konsentrasi
        robust = robust_stats(all_trades)
        m = {**m, "se_avg_R": se, "z_vs_zero": z, "ci95_lo": ci_lo,
             "ci95_hi": ci_hi, **SVB.extra(all_trades),
             "per_symbol_trades": per_symbol,
             "paired_vs_baseline_tp2": SVB.paired_diff(all_trades, base_tr),
             "paired_vs_sl05atr_tp2": SVB.paired_diff(all_trades, sl05_tr),
             "reversal_diagnostics": diag_all,
             "robust_stats": robust}
        results[name] = m
        trades_store[name] = all_trades
        print(f"  {name}: {m['trades']} trades, win {m['win_rate']}%, "
              f"avg {m['avg_R']}R (SE {m['se_avg_R']}, CI [{m['ci95_lo']},{m['ci95_hi']}]), "
              f"PF {m['profit_factor']}, MDD {m['max_drawdown_R']}R, "
              f"total {m['total_R']}R, hold {m['hold_candles_mean']} candle, "
              f"fee002 {m['fee_002_avg_R']}R, fee004 {m['fee_004_avg_R']}R, "
              f"reasons {m['exit_reasons']}, "
              f"paired-vs-base {m['paired_vs_baseline_tp2']['mean_diff_R']}R "
              f"(z {m['paired_vs_baseline_tp2']['z_diff']}), "
              f"paired-vs-sl05 {m['paired_vs_sl05atr_tp2']['mean_diff_R']}R "
              f"(z {m['paired_vs_sl05atr_tp2']['z_diff']})")
        print(f"    robust: median {robust['median_R']}R, winsorized(clip10) "
              f"{robust['winsorized_mean_R_clip10']}R, top-10 trades "
              f"{robust['top10_trades_share_pct_total_R']}% of total R")
        print(f"    reversal diagnostics: {diag_all}")

    with open(os.path.join(WORKDIR, "backtest_exit_variants_results.json"), "w") as f:
        json.dump({
            "window": "2025-01-01..2025-10-31", "tf": "15m",
            "source": "Binance UM klines, data.binance.vision",
            "symbols": B.SYMBOLS,
            "config": "screened top3/bottom3 vol>5M, vol=mult, avoid=on, "
                      "timeout 48h, SL wins ties, 1 position/symbol; "
                      "SL always active as catastrophic stop; "
                      "reversal exit at close of the crossing candle",
            "baseline_reference": {
                "base_baseline_tp2": {"trades": 3845, "win_rate": 38.73,
                                      "avg_R": 0.162, "profit_factor": 1.264,
                                      "max_drawdown_R": 96},
                "base_sl05atr_tp2": {"trades": 2941, "win_rate": 43.3,
                                     "avg_R": 0.292, "profit_factor": 1.516,
                                     "max_drawdown_R": 68.7}},
            "baseline_robust": {
                "base_baseline_tp2": robust_stats(base_tr),
                "base_sl05atr_tp2": robust_stats(sl05_tr)},
            "results": results,
            "trades": trades_store,
        }, f, indent=1)
    print("[exit-variants] results saved to backtest_exit_variants_results.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
