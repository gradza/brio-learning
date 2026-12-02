#!/usr/bin/env python3
"""Runner backtest HuffKi24015 — Bollinger Band x EMA50, 6 kombinasi.

Pemakaian:
  python3 huffki_runner.py               # semua 6 kombinasi
  python3 huffki_runner.py --combo S0-SLema  # satu kombinasi (debug)

Output: huffki_results.json (semua trade + ringkasan per kombinasi).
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
import huffki_engine as E
import backtest as B

COMBOS = [
    {"tag": "S0-SLema", "squeeze_on": False, "sl_mode": "ema"},
    {"tag": "S0-SLbrk", "squeeze_on": False, "sl_mode": "brk"},
    {"tag": "S0-SLmid", "squeeze_on": False, "sl_mode": "mid"},
    {"tag": "S1-SLema", "squeeze_on": True, "sl_mode": "ema"},
    {"tag": "S1-SLbrk", "squeeze_on": True, "sl_mode": "brk"},
    {"tag": "S1-SLmid", "squeeze_on": True, "sl_mode": "mid"},
]


def t_stat(trades):
    if len(trades) < 2:
        return None
    xs = [t["outcome_R"] for t in trades]
    m = sum(xs) / len(xs)
    sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
    if sd == 0:
        return None
    return round(m / (sd / math.sqrt(len(xs))), 2)


def ex_top10_avg_R(trades):
    if len(trades) <= 10:
        return None
    s = sorted((t["outcome_R"] for t in trades), reverse=True)
    rest = s[10:]
    return round(sum(rest) / len(rest), 3)


def per_symbol_metrics(trades, symbols):
    out = {}
    for s in symbols:
        tr = [t for t in trades if t["symbol"] == s]
        if not tr:
            out[s] = {"n": 0}
            continue
        m = B.metrics(tr)
        out[s] = {"n": m["trades"], "avg_R": m["avg_R"],
                  "total_R": m["total_R"], "win_rate": m["win_rate"],
                  "profit_factor": m["profit_factor"]}
    return out


def summarize(tag, combo, res):
    trades = res["trades"]
    is_tr = [t for t in trades if t["period"] == "IS"]
    oos_tr = [t for t in trades if t["period"] == "OOS"]
    xaut_oos = [t for t in oos_tr if t["symbol"] == "XAUT"]
    xaut_is = [t for t in is_tr if t["symbol"] == "XAUT"]
    crypto_oos = [t for t in oos_tr if t["symbol"] != "XAUT"]
    crypto_is = [t for t in is_tr if t["symbol"] != "XAUT"]
    out = {
        "tag": tag,
        "squeeze_on": combo["squeeze_on"],
        "sl_mode": combo["sl_mode"],
        "funnel": res["funnel"],
        "open_left_excluded": res["open_left"],
        "metrics_all": B.metrics(trades),
        "metrics_IS_2024": B.metrics(is_tr),
        "metrics_OOS_2025": B.metrics(oos_tr),
        "metrics_OOS_crypto_only": B.metrics(crypto_oos),
        "metrics_OOS_XAUT_only": B.metrics(xaut_oos),
        "metrics_IS_crypto_only": B.metrics(crypto_is),
        "metrics_IS_XAUT_only": B.metrics(xaut_is),
        "t_stat_IS": t_stat(is_tr),
        "t_stat_OOS": t_stat(oos_tr),
        "t_stat_OOS_crypto": t_stat(crypto_oos),
        "t_stat_OOS_XAUT": t_stat(xaut_oos),
        "fee_adjusted_IS_0.04pct": B.fee_adjusted(is_tr, 0.0004),
        "fee_adjusted_OOS_0.04pct": B.fee_adjusted(oos_tr, 0.0004),
        "fee_adjusted_OOS_crypto_0.04pct": B.fee_adjusted(crypto_oos, 0.0004),
        "fee_adjusted_OOS_XAUT_0.04pct": B.fee_adjusted(xaut_oos, 0.0004),
        "ex_top10_OOS_avg_R": ex_top10_avg_R(oos_tr),
        "ex_top10_OOS_crypto_avg_R": ex_top10_avg_R(crypto_oos),
        "ex_top10_IS_avg_R": ex_top10_avg_R(is_tr),
        "exit_reasons_all": dict(Counter(t["reason"] for t in trades)),
        "exit_reasons_IS": dict(Counter(t["reason"] for t in is_tr)),
        "exit_reasons_OOS": dict(Counter(t["reason"] for t in oos_tr)),
        "per_symbol_all": per_symbol_metrics(trades, E.SYMBOLS),
        "per_symbol_IS": per_symbol_metrics(is_tr, E.SYMBOLS),
        "per_symbol_OOS": per_symbol_metrics(oos_tr, E.SYMBOLS),
        "signals_per_day_IS": None,
        "signals_per_day_OOS": None,
    }
    ent_is = sum(1 for t in is_tr)
    ent_oos = sum(1 for t in oos_tr)
    out["signals_per_day_IS"] = round(ent_is / E.DAYS_IS, 3)
    out["signals_per_day_OOS"] = round(ent_oos / E.DAYS_OOS, 3)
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
    ap.add_argument("--combo", default=None)
    args = ap.parse_args()
    combos = [c for c in COMBOS if args.combo is None or c["tag"] == args.combo]
    if not combos:
        print(f"combo tidak dikenal: {args.combo}")
        return 1
    t0 = time.time()
    print("[huffki] memuat data...", flush=True)
    data, missing = E.load_all()
    for sym in E.SYMBOLS:
        n = len(data[sym])
        first = data[sym][0]["ts"] if n else None
        last = data[sym][-1]["ts"] if n else None
        import datetime
        f = datetime.datetime.fromtimestamp(first / 1000,
                                            datetime.timezone.utc) if first else None
        l = datetime.datetime.fromtimestamp(last / 1000,
                                            datetime.timezone.utc) if last else None
        gaps = sum(1 for a, b in zip(data[sym], data[sym][1:])
                   if b["ts"] - a["ts"] != E.MS_30M)
        print(f"  {sym}: {n} candle {f} .. {l} gap30m={gaps} "
              f"missing_zips={missing[sym]}", flush=True)
    print("[huffki] menghitung indikator...", flush=True)
    ind = {sym: E.compute_indicators(data[sym]) for sym in E.SYMBOLS}
    results = {"meta": {
        "method": "HuffKi24015 Bollinger Band x EMA50 (XAUUSD M30)",
        "spec": "STUDY.md (28 Nov 2026)",
        "data": ("Binance spot klines 30m (data.binance.vision monthly zips) "
                 "untuk 15 simbol kripto; XAUT dari OKX spot history-candles "
                 "API (Binance tidak punya histori XAUTUSDT 2024-2025)"),
        "window": "IS 2024 / OOS Jan-Okt 2025, warmup Des 2023",
        "fee": "0.04% dilaporkan terpisah",
        "combos": [c["tag"] for c in COMBOS],
    }, "summaries": {}, "trades": {}}
    for combo in combos:
        print(f"[huffki] menjalankan {combo['tag']} ...", flush=True)
        res = E.run_combo(data, ind, combo["squeeze_on"], combo["sl_mode"])
        s = summarize(combo["tag"], combo, res)
        s["passes_target"] = passes_target(s)
        results["summaries"][combo["tag"]] = s
        results["trades"][combo["tag"]] = res["trades"]
        o = s["metrics_OOS_2025"]
        i = s["metrics_IS_2024"]
        print(f"  {combo['tag']}: IS avgR {i['avg_R']} (n={i['trades']}) | "
              f"OOS avgR {o['avg_R']} PF {o['profit_factor']} (n={o['trades']}) "
              f"WR {o['win_rate']}% t={s['t_stat_OOS']} "
              f"fee-adj {s['fee_adjusted_OOS_0.04pct']['avg_R_adj']} | "
              f"{'LOLOS' if s['passes_target'] else 'GAGAL'}", flush=True)
    with open(os.path.join(HERE, "huffki_results.json"), "w") as f:
        json.dump(results, f, indent=1)
    print(f"[huffki] selesai dalam {time.time() - t0:.1f}s -> "
          f"huffki_results.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
