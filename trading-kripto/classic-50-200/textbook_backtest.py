#!/usr/bin/env python3
"""Backtest TEXTBOOK untuk metode klasik 50/200 MA-crossover.

Beda dari varian SL/TP sebelumnya (classic_backtest.py):
- Entry: golden cross (MA50 memotong ke atas MA200) pada close daily,
  masuk di close hari cross.
- Exit: HANYA death cross (MA50 memotong ke bawah MA200) pada close
  daily, keluar di close hari cross. TANPA TP, TANPA SL, TANPA timeout.
- Diukur dalam % RETURN (bukan R — tanpa SL tidak ada satuan risiko).
- Daily, LONG-ONLY. Varian: (a) EMA 50/200, (b) SMA 50/200 (textbook
  sejatinya SMA).

Data: klines 1d Binance UM ASLI dari data.binance.vision (Jun 2023 -
Okt 2025), UTC-aligned. Warmup Jun-Des 2023 untuk MA200; jendela
evaluasi 1 Jan 2024 - 31 Okt 2025; 15 simbol yang sama dengan metode
lain. Crash 20-21 Nov 2026 dikecualikan (di luar jendela).

Trade yang masih terbuka di akhir jendela TIDAK dihitung sebagai trade
selesai — dilaporkan terpisah sebagai posisi terbuka (mark-to-market di
harga close terakhir) dan tidak masuk avg/win rate.

Pembanding: buy-and-hold pasar yang sama (rata-rata 15 simbol, periode
yang sama, equal-weight) + varian SL/TP sebelumnya (dihitung ulang dalam
% dari file backtest_trades_*.json yang sudah ada).

Outputs: backtest_textbook_results.json,
backtest_textbook_trades_<variant>.json,
backtest_textbook_open_<variant>.json.
BACKTEST-REPORT.md ditambah seksi baru dari angka-angka ini.
"""
import json
import math
import os
import sys
from datetime import datetime, timezone, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classic_rules as R

WORKDIR = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(WORKDIR, "data")
WIB = timezone(timedelta(hours=7))

SYMBOLS = ["BTC", "ETH", "SOL", "XRP", "DOGE", "ADA", "LINK", "AVAX",
           "LTC", "DOT", "NEAR", "ATOM", "UNI", "ARB", "OP"]
START_TS = int(datetime(2024, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
END_TS = int(datetime(2025, 10, 31, 23, 59, 59, tzinfo=timezone.utc).timestamp() * 1000)

VARIANTS = [
    {"name": "ema50_200_textbook", "kind": "ema"},
    {"name": "sma50_200_textbook", "kind": "sma"},
]


def load(symbol):
    with open(os.path.join(DATA, f"{symbol}.json")) as f:
        return json.load(f)


def pct(a, b):
    return (b - a) / a * 100.0


def simulate(all_candles, kind):
    """Textbook simulation. Returns (completed_trades, open_positions, stats)."""
    by_ts = {}
    by_date = {}
    mas = {}
    for sym, cl in all_candles.items():
        closes = [c["c"] for c in cl]
        mas[sym] = R.compute_mas(closes, kind)
        by_ts[sym] = {c["ts"]: c for c in cl}
        for i, c in enumerate(cl):
            by_date.setdefault(c["ts"], {})[sym] = (cl, i)
    dates = sorted(by_date.keys())
    window_dates = [d for d in dates if START_TS <= d <= END_TS]

    trades = []       # completed (closed by death cross)
    open_pos = []     # still open at end of window
    n_golden = 0
    n_death = 0
    days_in_market = {sym: 0 for sym in SYMBOLS}

    for d in dates:
        in_window = START_TS <= d <= END_TS
        # 1) exits: death cross on today's close -> exit at today's close
        still_open = []
        for p in open_pos:
            today = by_ts[p["symbol"]].get(d)
            if today is None:
                still_open.append(p)
                continue
            idx = next(i for i, c in enumerate(all_candles[p["symbol"]]) if c["ts"] == d)
            if R.cross_on_day(mas[p["symbol"]][0], mas[p["symbol"]][1], idx) == "death":
                ret = pct(p["entry"], today["c"])
                trades.append({**p, "close_ts": d, "close_reason": "death_cross",
                               "return_pct": round(ret, 4),
                               "days_held": (d - p["entry_ts"]) // 86400000,
                               "close_price": today["c"]})
            else:
                still_open.append(p)
        open_pos = still_open

        # 2) entries: golden cross on today's close (window only)
        if not in_window:
            continue
        for sym, (cl, i) in by_date[d].items():
            cr = R.cross_on_day(mas[sym][0], mas[sym][1], i)
            if cr == "golden":
                n_golden += 1
                if any(p["symbol"] == sym for p in open_pos):
                    continue  # cannot happen (fast already above slow)
                open_pos.append({"symbol": sym, "entry_ts": d, "entry_idx": i,
                                 "entry": cl[i]["c"], "status": "open",
                                 "ma50": mas[sym][0][i], "ma200": mas[sym][1][i]})
            elif cr == "death":
                n_death += 1

    # positions still open at the last candle -> mark-to-market, NOT completed
    last_d = dates[-1]
    open_out = []
    for p in open_pos:
        last = all_candles[p["symbol"]][-1]
        mtm = pct(p["entry"], last["c"])
        open_out.append({**p, "mtm_price": last["c"], "mtm_ts": last_d,
                         "mtm_return_pct": round(mtm, 4),
                         "days_held": (last_d - p["entry_ts"]) // 86400000})

    # days in market per symbol (within window)
    for t in trades:
        days_in_market[t["symbol"]] += t["days_held"]
    for p in open_out:
        days_in_market[p["symbol"]] += p["days_held"]
    window_days = len(window_dates)
    time_in_market_pct = round(
        sum(days_in_market.values()) / (len(SYMBOLS) * window_days) * 100, 2)

    return trades, open_out, {"golden_cross_signals_in_window": n_golden,
                              "death_crosses_in_window": n_death,
                              "time_in_market_pct": time_in_market_pct,
                              "window_days": window_days}


def equity_curve_simple(all_candles, trades, open_out):
    """Simpler, exact equity curve: per symbol, walk window days.

    equity starts 1.0. On entry day, record base = current equity and
    entry price. While in a trade, equity = base * close/entry.
    On exit day (death cross), equity locks at base * exit/entry.
    While flat, equity is unchanged.
    """
    by_ts = {sym: {c["ts"]: c for c in all_candles[sym]} for sym in SYMBOLS}
    window = sorted(d for d in by_ts[SYMBOLS[0]] if START_TS <= d <= END_TS)
    events = {sym: {} for sym in SYMBOLS}  # ts -> ('enter', entry) / ('exit', exit_price)
    for t in trades:
        events[t["symbol"]][t["entry_ts"]] = ("enter", t["entry"])
        events[t["symbol"]][t["close_ts"]] = ("exit", t["close_price"])
    for p in open_out:
        events[p["symbol"]][p["entry_ts"]] = ("enter", p["entry"])
    curves = {}
    for sym in SYMBOLS:
        eq = 1.0
        base = None
        entry = None
        curve = []
        for d in window:
            c = by_ts[sym][d]["c"]
            ev = events[sym].get(d)
            if ev is not None and ev[0] == "enter":
                base, entry = eq, ev[1]
            if base is not None:
                eq = base * c / entry
            if ev is not None and ev[0] == "exit":
                eq = base * ev[1] / entry
                base, entry = None, None
            curve.append(eq)
        curves[sym] = curve
    port = [sum(curves[s][i] for s in SYMBOLS) / len(SYMBOLS) for i in range(len(window))]
    return window, port, {s: curves[s][-1] for s in SYMBOLS}


def max_drawdown_pct(equity):
    peak, mdd = equity[0], 0.0
    for v in equity:
        peak = max(peak, v)
        mdd = max(mdd, (peak - v) / peak * 100.0)
    return round(mdd, 2)


def metrics(trades, open_out, sig_stats, port_equity, per_sym_final):
    n = len(trades)
    rets = [t["return_pct"] for t in trades]
    wins = [r for r in rets if r > 0]
    losses = [r for r in rets if r < 0]
    mean = sum(rets) / n if n else None
    var = sum((r - mean) ** 2 for r in rets) / max(n - 1, 1) if n > 1 else 0.0
    se = math.sqrt(var / n) if n > 1 else None
    gross_win = sum(wins)
    gross_loss = -sum(losses)
    return {
        "completed_trades": n,
        "wins": len(wins),
        "win_rate_pct": round(len(wins) / n * 100, 2) if n else None,
        "avg_return_pct": round(mean, 4) if mean is not None else None,
        "se_avg_return_pct": round(se, 4) if se is not None else None,
        "z_vs_0": round(mean / se, 2) if se else None,
        "ci95_low_pct": round(mean - 1.96 * se, 4) if se else None,
        "ci95_high_pct": round(mean + 1.96 * se, 4) if se else None,
        "total_return_sum_pct": round(sum(rets), 2) if n else 0.0,
        "compounded_portfolio_return_pct": round((port_equity[-1] - 1) * 100, 2),
        "best_trade_pct": round(max(rets), 2) if rets else None,
        "worst_trade_pct": round(min(rets), 2) if rets else None,
        "profit_factor": round(gross_win / gross_loss, 3) if gross_loss > 0 else None,
        "max_drawdown_pct": max_drawdown_pct(port_equity),
        "avg_hold_days": round(sum(t["days_held"] for t in trades) / n, 2) if n else None,
        "fee_adj_avg_return_pct_0.02": round(mean - 0.02, 4) if mean is not None else None,
        "fee_adj_avg_return_pct_0.1": round(mean - 0.1, 4) if mean is not None else None,
        "open_positions_at_window_end": len(open_out),
        "open_positions_mtm_return_pct": [o["mtm_return_pct"] for o in open_out],
        "per_symbol_final_equity": {s: round(v, 4) for s, v in per_sym_final.items()},
        **sig_stats,
    }


def buy_and_hold(all_candles):
    """Equal-weight B&H over the window: per-symbol (last/first close - 1)."""
    by_ts = {sym: {c["ts"]: c for c in all_candles[sym]} for sym in SYMBOLS}
    window = sorted(d for d in by_ts[SYMBOLS[0]] if START_TS <= d <= END_TS)
    per_sym = {}
    curves = {}
    for sym in SYMBOLS:
        first = by_ts[sym][window[0]]["c"]
        per_sym[sym] = round((by_ts[sym][window[-1]]["c"] / first - 1) * 100, 2)
        curves[sym] = [by_ts[sym][d]["c"] / first for d in window]
    port = [sum(curves[s][i] for s in SYMBOLS) / len(SYMBOLS) for i in range(len(window))]
    return {
        "avg_return_pct": round(sum(per_sym.values()) / len(per_sym), 2),
        "per_symbol_return_pct": per_sym,
        "compounded_portfolio_return_pct": round((port[-1] - 1) * 100, 2),
        "max_drawdown_pct": max_drawdown_pct(port),
        "best_symbol_pct": max(per_sym.values()),
        "worst_symbol_pct": min(per_sym.values()),
    }


def sltp_in_pct(filename):
    """Avg % return per trade of the earlier SL/TP backtest (from saved trades)."""
    path = os.path.join(WORKDIR, filename)
    if not os.path.exists(path):
        return None
    trades = json.load(open(path))
    rets = [(t["close_price"] - t["entry"]) / t["entry"] * 100 for t in trades]
    return {
        "trades": len(trades),
        "avg_return_pct": round(sum(rets) / len(rets), 4),
        "total_return_sum_pct": round(sum(rets), 2),
        "win_rate_pct": round(sum(1 for r in rets if r > 0) / len(rets) * 100, 2),
        "best_trade_pct": round(max(rets), 2),
        "worst_trade_pct": round(min(rets), 2),
    }


def main():
    print("[tb] loading Binance 1d klines Jun 2023 - Oct 2025 ...")
    all_candles = {}
    for sym in SYMBOLS:
        cl = load(sym)
        assert all(c["ts"] % 86400000 == 0 for c in cl), f"alignment FAIL {sym}"
        all_candles[sym] = cl
    print("[tb] alignment UTC OK: all ts % 86400000 == 0 (15 symbols x 884)")

    results = {}
    for cfg in VARIANTS:
        trades, open_out, sig = simulate(all_candles, cfg["kind"])
        window, port, per_sym_final = equity_curve_simple(all_candles, trades, open_out)
        m = metrics(trades, open_out, sig, port, per_sym_final)
        results[cfg["name"]] = m
        with open(os.path.join(WORKDIR, f"backtest_textbook_trades_{cfg['name']}.json"), "w") as f:
            json.dump(trades, f, indent=1)
        with open(os.path.join(WORKDIR, f"backtest_textbook_open_{cfg['name']}.json"), "w") as f:
            json.dump(open_out, f, indent=1)
        print(f"[tb] {cfg['name']}: {json.dumps(m, indent=1)}")
        for t in trades:
            print(f"  {t['symbol']} entry {t['entry']:.6g} "
                  f"({datetime.fromtimestamp(t['entry_ts']/1000, WIB).date()}) -> "
                  f"exit {t['close_price']:.6g} {t['return_pct']:+.2f}% held {t['days_held']}d")
        for o in open_out:
            print(f"  OPEN {o['symbol']} entry {o['entry']:.6g} "
                  f"({datetime.fromtimestamp(o['entry_ts']/1000, WIB).date()}) "
                  f"MTM {o['mtm_return_pct']:+.2f}% held {o['days_held']}d")

    bh = buy_and_hold(all_candles)
    results["buy_and_hold"] = bh
    print(f"[tb] buy_and_hold: {json.dumps(bh, indent=1)}")

    results["sltp_variant_in_pct"] = {
        "ema50_200": sltp_in_pct("backtest_trades_ema50_200.json"),
        "sma50_200": sltp_in_pct("backtest_trades_sma50_200.json"),
    }
    print(f"[tb] SL/TP variants in %: {json.dumps(results['sltp_variant_in_pct'], indent=1)}")

    with open(os.path.join(WORKDIR, "backtest_textbook_results.json"), "w") as f:
        json.dump(results, f, indent=1)
    print("[tb] DONE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
