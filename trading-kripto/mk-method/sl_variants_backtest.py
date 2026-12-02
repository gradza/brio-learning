#!/usr/bin/env python3
"""Backtest varian SL untuk metode 15M (MK-Method #1 dan MTF-1H-EMA50 #2).

Tindak lanjut ANALISIS-SL-REVERSAL.md: SL baseline (max(low candle, EMA21))
terlalu ketat (median risiko 0,5%; 3 dari 4 trade SL nyata 0,05-0,13%).
Grid ini menguji SL yang lebih lebar x TP yang lebih kecil, apel-ke-apel
dengan backtest screened sebelumnya.

Konfigurasi (IDENTIK dengan screened_backtest.py / mtf_backtest.py):
  - Screening: top-3 gainers (long) / bottom-3 losers (short) harian dari
    15 simbol + vol 24j > $5M; vol=mult 1,5x-prev; avoid=on.
  - Jendela Jan-Okt 2025, 15 simbol, klines Binance UM 15M (data.binance.vision).
  - Entry di close candle sinyal; exit sentuhan pertama TP atau SL;
    SL menang bila seri di satu candle; timeout 48j (192 candle) close di
    market; satu posisi per simbol.
  - Metode #2: filter MTF LONG hanya bila close 1H terakhir di atas EMA 50
    (1H); SHORT hanya bila di bawah.

Grid (HANYA SL dan TP yang berubah):
  SL in {baseline: max(low,EMA21) / min(high,EMA21),
         lowonly: low candle / high candle,
         ema21-0.5atr: EMA21 -/+ 0,5xATR(14),
         ema21-1atr: EMA21 -/+ 1xATR(14),
         minrisk-0.5pct: risiko = max(risiko baseline, 0,5% entry)}
  TP in {1R, 1,5R, 2R}  (baseline 2R)

Cek konsistensi: baseline #1 harus mereproduksi screened avoid=on
(3.845 trade, win 38,73%, avg +0,162R, PF 1,264, MDD ~96R) dan
baseline #2 MTF-1H (2.424 trade, win 39,23%, avg +0,177R, PF 1,291,
MDD 59R). Bila tidak cocok, STOP — jangan percaya grid-nya.

Fee: biaya round-trip dalam R = fee_pct / risk_pct (rumus yang sama
dengan fee_screened.py / mtf_backtest.py).
Statistik: SE + CI 95% per varian, dan paired-diff vs baseline pada
trade yang cocok (symbol, entry_ts) — bukti apakah perbaikan itu nyata
atau cuma noise dari trade yang sama.
"""
import json
import math
import os
import statistics
import sys
from datetime import datetime, timezone

MK = os.path.dirname(os.path.abspath(__file__))
MTF = os.path.join(MK, "..", "mk-method-mtf")
sys.path.insert(0, os.path.abspath(MK))
sys.path.insert(0, os.path.abspath(MTF))
import mk_rules as R
import backtest as B
import screened_backtest as SB
import mtf_backtest as MB

WORKDIR = MK
MAX_HOLD = 192  # 48h of 15m candles
MTF_PERIOD = 50

SL_VARIANTS = ["baseline", "lowonly", "ema21-0.5atr", "ema21-1atr",
               "minrisk-0.5pct"]
TP_MULTS = [1.0, 1.5, 2.0]


def sl_price(direction, sl_variant, entry, low, high, ema21, atr14):
    """SL price for one variant. Long: below entry. Short: above entry."""
    if direction == "long":
        base = max(low, ema21)
        if sl_variant == "baseline":
            return base
        if sl_variant == "lowonly":
            return low
        if sl_variant == "ema21-0.5atr":
            return ema21 - 0.5 * atr14
        if sl_variant == "ema21-1atr":
            return ema21 - 1.0 * atr14
        if sl_variant == "minrisk-0.5pct":
            return entry - max(entry - base, 0.005 * entry)
    else:
        base = min(high, ema21)
        if sl_variant == "baseline":
            return base
        if sl_variant == "lowonly":
            return high
        if sl_variant == "ema21-0.5atr":
            return ema21 + 0.5 * atr14
        if sl_variant == "ema21-1atr":
            return ema21 + 1.0 * atr14
        if sl_variant == "minrisk-0.5pct":
            return entry + max(base - entry, 0.005 * entry)
    raise ValueError(sl_variant)


def simulate(events, candles, tp_mult):
    """Generalised trade simulation: TP hit -> +tp_mult R, SL hit -> -1 R,
    timeout 48h -> signed move / risk. SL wins same-candle ties.
    events: dicts {i, direction, entry, sl, risk}. One open position per
    symbol; signals during an open position are skipped."""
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
        tp = entry + tp_mult * risk if direction == "long" else entry - tp_mult * risk
        outcome, reason, exit_idx, exit_price = None, None, None, None
        for j in range(i + 1, i + MAX_HOLD + 1):
            c = candles[j]
            if direction == "long":
                sl_hit = c["l"] <= sl
                tp_hit = c["h"] >= tp
            else:
                sl_hit = c["h"] >= sl
                tp_hit = c["l"] <= tp
            if sl_hit and tp_hit:
                outcome, reason = -1.0, "sl"
                exit_idx, exit_price = j, sl
                break
            if sl_hit:
                outcome, reason = -1.0, "sl"
                exit_idx, exit_price = j, sl
                break
            if tp_hit:
                outcome, reason = tp_mult, "tp"
                exit_idx, exit_price = j, tp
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
                       "exit_ts": candles[exit_idx]["ts"],
                       "exit_price": exit_price, "outcome_R": outcome,
                       "reason": reason})
    return trades


def se_ci(trades):
    """SE of avg R, z vs zero, 95% CI."""
    vals = [t["outcome_R"] for t in trades]
    if len(vals) < 2:
        return None, None, None, None
    mean = statistics.mean(vals)
    se = statistics.stdev(vals) / math.sqrt(len(vals))
    z = mean / se if se else None
    return (round(se, 4), round(z, 2) if z is not None else None,
            round(mean - 1.96 * se, 3), round(mean + 1.96 * se, 3))


def fee_adjusted(trades, fee_pct):
    adj = []
    for t in trades:
        rp = abs(t["entry"] - t["sl"]) / t["entry"] * 100.0
        adj.append(t["outcome_R"] - fee_pct / rp)
    return round(statistics.mean(adj), 3) if adj else None


def extra(trades):
    rps = [abs(t["entry"] - t["sl"]) / t["entry"] * 100.0 for t in trades]
    holds = [(t["exit_ts"] - t["entry_ts"]) / 900000 for t in trades]
    reasons = {}
    for t in trades:
        reasons[t["reason"]] = reasons.get(t["reason"], 0) + 1
    return {
        "risk_pct_mean": round(statistics.mean(rps), 3) if rps else None,
        "risk_pct_median": round(statistics.median(rps), 3) if rps else None,
        "hold_candles_mean": round(statistics.mean(holds), 1) if holds else None,
        "hold_hours_mean": round(statistics.mean(holds) * 0.25, 1) if holds else None,
        "fee_002_avg_R": fee_adjusted(trades, 0.02),
        "fee_004_avg_R": fee_adjusted(trades, 0.04),
        "exit_reasons": reasons,
    }


def paired_diff(trades_a, trades_b):
    """Paired diff (a - b) on trades matched by (symbol, entry_ts).
    Returns mean diff, SE, z, counts. a = variant, b = baseline."""
    da = {(t["symbol"], t["entry_ts"]): t["outcome_R"] for t in trades_a}
    db = {(t["symbol"], t["entry_ts"]): t["outcome_R"] for t in trades_b}
    keys = sorted(set(da) & set(db))
    if len(keys) < 2:
        return {"n_matched": len(keys), "mean_diff_R": None, "se_diff": None,
                "z_diff": None, "n_variant_only": len(da) - len(keys),
                "n_baseline_only": len(db) - len(keys)}
    diffs = [da[k] - db[k] for k in keys]
    mean = statistics.mean(diffs)
    se = statistics.stdev(diffs) / math.sqrt(len(diffs))
    return {"n_matched": len(keys), "mean_diff_R": round(mean, 4),
            "se_diff": round(se, 4),
            "z_diff": round(mean / se, 2) if se else None,
            "n_variant_only": len(da) - len(keys),
            "n_baseline_only": len(db) - len(keys)}


def main():
    print("[sl-variants] loading klines with quote volume...")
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

    print("[sl-variants] generating signal events (vol=mult, avoid=on)...")
    raw = {}  # sym -> list of {i, direction, entry, low, high, ema21, atr14, mtf1h_ok}
    for sym in B.SYMBOLS:
        candles = data[sym]
        closes = [c["c"] for c in candles]
        ema21 = R.ema(closes)
        atr14 = R.atr(candles)
        h1 = R.resample_1h(candles)
        h1_ema50 = R.ema([c["c"] for c in h1], MTF_PERIOD)
        map1h = MB.mtf_index_map(candles, h1, 3600000)
        ev_list = []
        for i in range(21, len(candles)):
            d = datetime.fromtimestamp(candles[i]["ts"] / 1000,
                                       timezone.utc).date().isoformat()
            for direction in ("long", "short"):
                if not allowed[(sym, d)][direction]:
                    continue
                ev = R.evaluate(candles, i, direction, ema21, atr14,
                                vol_mode="mult", avoid_on=True)
                if not ev["passed"]:
                    continue
                mtf1 = None
                hi = map1h[i]
                if hi >= 0 and h1_ema50[hi] is not None:
                    mtf1 = (h1[hi]["c"] > h1_ema50[hi] if direction == "long"
                            else h1[hi]["c"] < h1_ema50[hi])
                ev_list.append({"symbol": sym, "i": i, "direction": direction,
                                "entry": candles[i]["c"],
                                "low": candles[i]["l"], "high": candles[i]["h"],
                                "ema21": ema21[i], "atr14": atr14[i],
                                "mtf1h_ok": mtf1})
        raw[sym] = ev_list
        print(f"  {sym}: {len(ev_list)} screened signal events")

    # ---- consistency check: reproduce both baselines -------------------
    def build_events(method, sl_variant):
        out = {}
        for sym in B.SYMBOLS:
            evs = raw[sym]
            if method == "mtf1h":
                evs = [e for e in evs if e["mtf1h_ok"] is True]
            lst = []
            for e in evs:
                sl = sl_price(e["direction"], sl_variant, e["entry"],
                              e["low"], e["high"], e["ema21"], e["atr14"])
                risk = (e["entry"] - sl if e["direction"] == "long"
                        else sl - e["entry"])
                if risk <= 0 or risk / e["entry"] < 0.00001:
                    continue  # degenerate risk guard
                lst.append({"symbol": sym, "i": e["i"],
                            "direction": e["direction"], "entry": e["entry"],
                            "sl": sl, "risk": risk})
            out[sym] = lst
        return out

    def run(method, sl_variant, tp_mult):
        evs = build_events(method, sl_variant)
        all_trades, per_symbol = [], {}
        for sym in B.SYMBOLS:
            tr = simulate(evs[sym], data[sym], tp_mult)
            per_symbol[sym] = len(tr)
            all_trades.extend(tr)
        m = B.metrics(all_trades)
        se, z, ci_lo, ci_hi = se_ci(all_trades)
        return all_trades, {**m, "se_avg_R": se, "z_vs_zero": z,
                            "ci95_lo": ci_lo, "ci95_hi": ci_hi,
                            **extra(all_trades),
                            "per_symbol_trades": per_symbol}

    print("[sl-variants] consistency check vs published baselines...")
    base1_tr, base1 = run("base", "baseline", 2.0)
    base2_tr, base2 = run("mtf1h", "baseline", 2.0)
    print(f"  BASE #1: {base1['trades']} trades, win {base1['win_rate']}%, "
          f"avg {base1['avg_R']}R, PF {base1['profit_factor']}, "
          f"MDD {base1['max_drawdown_R']}R  (target 3845 / 38.73 / +0.162 / 1.264 / ~96)")
    print(f"  BASE #2: {base2['trades']} trades, win {base2['win_rate']}%, "
          f"avg {base2['avg_R']}R, PF {base2['profit_factor']}, "
          f"MDD {base2['max_drawdown_R']}R  (target 2424 / 39.23 / +0.177 / 1.291 / 59)")
    ok1 = (base1["trades"] == 3845 and abs(base1["avg_R"] - 0.162) <= 0.002
           and abs(base1["profit_factor"] - 1.264) <= 0.01
           and abs(base1["max_drawdown_R"] - 96) <= 2)
    ok2 = (base2["trades"] == 2424 and abs(base2["avg_R"] - 0.177) <= 0.002
           and abs(base2["profit_factor"] - 1.291) <= 0.01
           and abs(base2["max_drawdown_R"] - 59) <= 2)
    print(f"  consistency: #1 {'OK' if ok1 else 'MISMATCH'}, "
          f"#2 {'OK' if ok2 else 'MISMATCH'}")
    if not (ok1 and ok2):
        print("[sl-variants] ABORT: baseline reproduction failed.")
        return 1

    # ---- full grid ------------------------------------------------------
    results = {}
    trades_store = {"base_baseline_tp2": base1_tr, "mtf1h_baseline_tp2": base2_tr}
    baselines = {"base": (base1_tr, base1), "mtf1h": (base2_tr, base2)}
    for method in ("base", "mtf1h"):
        for sl_variant in SL_VARIANTS:
            for tp_mult in TP_MULTS:
                name = f"{method} | SL={sl_variant} | TP={tp_mult}R"
                if sl_variant == "baseline" and tp_mult == 2.0:
                    tr, m = baselines[method]
                    m = {**m, "paired_vs_baseline": {
                        "n_matched": len(tr), "mean_diff_R": 0.0,
                        "se_diff": 0.0, "z_diff": None,
                        "n_variant_only": 0, "n_baseline_only": 0}}
                else:
                    tr, m = run(method, sl_variant, tp_mult)
                    m = {**m, "paired_vs_baseline": paired_diff(
                        tr, baselines[method][0])}
                results[name] = m
                print(f"  {name}: {m['trades']} trades, win {m['win_rate']}%, "
                      f"avg {m['avg_R']}R (SE {m['se_avg_R']}, "
                      f"CI [{m['ci95_lo']},{m['ci95_hi']}]), "
                      f"PF {m['profit_factor']}, MDD {m['max_drawdown_R']}R, "
                      f"total {m['total_R']}R, risk {m['risk_pct_mean']}%, "
                      f"fee002 {m['fee_002_avg_R']}R, fee004 {m['fee_004_avg_R']}R, "
                      f"paired-diff {m['paired_vs_baseline']['mean_diff_R']}R "
                      f"(z {m['paired_vs_baseline']['z_diff']})")

    # save trades for the best combo per method (by avg R) for re-verification
    for method in ("base", "mtf1h"):
        cands = [(k, v) for k, v in results.items()
                 if k.startswith(method + " |")]
        best = max(cands, key=lambda kv: kv[1]["avg_R"])
        print(f"[sl-variants] best {method}: {best[0]} avg {best[1]['avg_R']}R")
        # re-run to capture trades (cheap: one combo)
        _, sl_variant, tp = best[0].split(" | ")
        sl_variant = sl_variant.replace("SL=", "")
        tp_mult = float(tp.replace("TP=", "").replace("R", ""))
        tr, _ = run(method, sl_variant, tp_mult)
        trades_store[f"{method}_best_{sl_variant}_tp{tp_mult}"] = tr

    with open(os.path.join(WORKDIR, "backtest_sl_variants_results.json"), "w") as f:
        json.dump({
            "window": "2025-01-01..2025-10-31", "tf": "15m",
            "source": "Binance UM klines, data.binance.vision",
            "symbols": B.SYMBOLS,
            "config": "screened top3/bottom3 vol>5M, vol=mult, avoid=on, "
                      "timeout 48h, SL wins ties, 1 position/symbol",
            "sl_variants": SL_VARIANTS, "tp_mults": TP_MULTS,
            "baseline_reference": {
                "base": {"trades": 3845, "win_rate": 38.73, "avg_R": 0.162,
                         "profit_factor": 1.264, "max_drawdown_R": 96},
                "mtf1h": {"trades": 2424, "win_rate": 39.23, "avg_R": 0.177,
                          "profit_factor": 1.291, "max_drawdown_R": 59}},
            "results": results,
            "trades": {k: v for k, v in trades_store.items()},
        }, f, indent=1)
    print("[sl-variants] results saved to backtest_sl_variants_results.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
