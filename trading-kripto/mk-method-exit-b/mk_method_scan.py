#!/usr/bin/env python3
"""mkbijaksana-method scanner — VARIAN B: exit sinyal berlawanan (paper test paralel).

Salinan dari ../mk-method-sl05atr/mk_method_scan.py, dengan SATU perubahan
besar: TIDAK ADA TP tetap. Exit terjadi saat muncul sinyal entry berlawanan
yang qualified (aturan entry lengkap, arah berlawanan, simbol sama),
dievaluasi pada SEMUA candle (tanpa screening harian) — replikasi persis
varian B di exit_variants_backtest.py (simulate_exit, exit_mode 'oppsig',
opp_set = opp_eval).

Entry TETAP seperti baseline/varian SL: screening top-200 CoinGecko (OKX USDT
perps), vol 24j > $5M, top 15 gainers + top 15 losers, entry 15M EMA 21
(body >=60%, wick <=20%, volume >=1,5x candle sebelumnya, avoid-filter ON).
SL = EMA21 - 0.5*ATR(14) (long) / EMA21 + 0.5*ATR(14) (short), replikasi
persis sl_price('ema21-0.5atr') di sl_variants_backtest.py — SL tetap aktif
sebagai pengaman katastrofe. Urutan cek per candle: SL intra-candle dulu
(SL menang seri), lalu exit sinyal berlawanan pada close candle itu.
Timeout 48j close di harga pasar. Pending fill: limit = close sinyal,
fill window 1 jam (aturan Melatix 24 Nov 14:30 WIB). Dedup 4j.

Backtest acuan (Jan-Okt 2025, screened, avoid=on): varian B: 2.580 trade,
win 34,3%, avg +0,615R, PF 2,079, MDD 128,4R, hold rata-rata 8,3 jam
(baseline +0,162R; SL-0.5ATR TP2R +0,292R). Paired-diff vs SL-0.5ATR TP2R
+0,303R (z 4,21, lolos Bonferroni); vs baseline +0,482R (z 6,60).
Median outcome -0,88R; winsorized (clip [-1,+10]R) +0,414R — kenaikan avg R
sebagian besar datang dari winner tanpa cap (outlier), bukan penyelamatan
loser. Forward test paralel atas persetujuan Melatix 24 Nov 14:54 WIB.
Forward test baseline/varian SL TIDAK diubah — varian ini ledger, method
Space, dan cron-nya sendiri, terpisah penuh.

Data sources (all PUBLIC, no API keys, no trading): sama seperti baseline
(CoinGecko top 200 sebagai proxy CMC; OKX USDT-SWAP; Binance geo-blocked).

Data sources (all PUBLIC, no API keys, no trading):
  - Universe top 200 by market cap: CoinGecko /coins/markets (free, no key).
    The plan allowed top 100 or 200 CoinMarketCap; CMC has no keyless route,
    so CoinGecko is used as the CMC proxy — recorded here and in the report.
  - Live screening + 15m klines: OKX USDT perpetual swaps
    (Binance public API is geo-blocked from this VM, Bybit is CloudFront-blocked;
    OKX is the closest equivalent: USDT perps, 24h tickers, 15m candles).
    Method screening is futures-based, so OKX SWAP matches the method.
  - Backtest uses genuine Binance futures klines from data.binance.vision
    (see backtest.py) — the archive is reachable even though the API is not.

Rules: see mk_rules.py (plan file is the authority).

Usage:
  python3 mk_method_scan.py            # scan only, print summary
  python3 mk_method_scan.py --paper    # scan + update paper ledger + daily log
  python3 mk_method_scan.py --top N    # check top N gainers + top N losers (default 15)

Outputs (workdir):
  runs/<YYYYMMDD-HHMM>.json   full run record
  signals-<YYYY-MM-DD>.md     human-readable signals of the day
  signals_state.json          dedup state (token+direction, 4h window)
  paper_ledger.json           paper positions (with --paper)
  paper-log-<YYYY-MM-DD>.md   paper events + running stats (with --paper)
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mk_rules as R

WORKDIR = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(WORKDIR, "data")
RUNS = os.path.join(WORKDIR, "runs")
WIB = timezone(timedelta(hours=7))

COINGECKO_URL = ("https://api.coingecko.com/api/v3/coins/markets"
                 "?vs_currency=usd&order=market_cap_desc&per_page=200&page=1"
                 "&sparkline=false")
OKX_INST_URL = "https://www.okx.com/api/v5/public/instruments?instType=SWAP"
OKX_TICK_URL = "https://www.okx.com/api/v5/market/tickers?instType=SWAP"
OKX_CANDLES_URL = "https://www.okx.com/api/v5/market/candles"

VOL_MIN_USD = 5_000_000
DEDUP_HOURS = 4
FILL_WINDOW_HOURS = 1
POSITION_MAX_HOURS = 48


def wib_now():
    return datetime.now(WIB)


def http_get(url, params=None, timeout=15, retries=2):
    last = None
    for _ in range(retries + 1):
        try:
            r = requests.get(url, params=params, timeout=timeout)
            r.raise_for_status()
            return r.json()
        except Exception as e:  # noqa: BLE001 - retry then surface
            last = e
            time.sleep(1)
    raise RuntimeError(f"GET {url} failed after retries: {last}")


# ---------------------------------------------------------------- universe
def load_universe():
    path = os.path.join(DATA, "universe.json")
    if os.path.exists(path):
        with open(path) as f:
            cached = json.load(f)
        age = time.time() - cached.get("fetched_at", 0)
        if age < 24 * 3600 and cached.get("coins"):
            return cached["coins"], "cache"
    data = http_get(COINGECKO_URL)
    coins = [{"id": c["id"], "symbol": c["symbol"].upper(),
              "name": c["name"], "rank": c["market_cap_rank"]}
             for c in data if c.get("market_cap_rank")]
    with open(path, "w") as f:
        json.dump({"fetched_at": time.time(), "source": "CoinGecko /coins/markets (CMC proxy)",
                   "coins": coins}, f, indent=1)
    return coins, "live"


def okx_usdt_swap_bases():
    data = http_get(OKX_INST_URL)
    bases = set()
    for inst in data.get("data", []):
        inst_id = inst.get("instId", "")
        if inst_id.endswith("-USDT-SWAP"):
            bases.add(inst_id.split("-")[0])
    return bases


def map_universe_to_okx(coins, bases):
    """Return {SYMBOL: instId} for top-200 coins that have an OKX USDT perp."""
    out = {}
    for c in coins:
        sym = c["symbol"]
        if sym in bases:
            out[sym] = f"{sym}-USDT-SWAP"
    return out


# ---------------------------------------------------------------- screening
def screen_watchlist(mapping, top_n):
    """Rank universe perps by 24h change; filter vol > $5M. Returns watchlist."""
    data = http_get(OKX_TICK_URL)
    tickers = {}
    for t in data.get("data", []):
        tickers[t["instId"]] = t
    rows = []
    for sym, inst_id in mapping.items():
        t = tickers.get(inst_id)
        if not t:
            continue
        try:
            last = float(t["last"])
            open24 = float(t["open24h"])
            vol = float(t["volCcy24h"])
        except (KeyError, ValueError):
            continue
        if open24 <= 0:
            continue
        rows.append({"symbol": sym, "instId": inst_id, "last": last,
                     "chg_pct": (last - open24) / open24 * 100.0, "vol24h": vol})
    rows = [r for r in rows if r["vol24h"] > VOL_MIN_USD]
    gainers = sorted(rows, key=lambda r: r["chg_pct"], reverse=True)[:top_n]
    losers = sorted(rows, key=lambda r: r["chg_pct"])[:top_n]
    watch = {}
    for r in gainers:
        watch[r["instId"]] = {**r, "side": "long"}
    for r in losers:
        watch[r["instId"]] = {**r, "side": "short"}
    return watch


def fetch_candles(inst_id, limit=100):
    """OKX 15m candles, chronological, closed candles only where possible.
    Returns list of {ts,o,h,l,c,v} (floats)."""
    data = http_get(OKX_CANDLES_URL, params={"instId": inst_id, "bar": "15m",
                                             "limit": str(limit)})
    raw = data.get("data", [])
    out = []
    for row in reversed(raw):  # API returns newest first
        confirm = row[8]
        out.append({"ts": int(row[0]), "o": float(row[1]), "h": float(row[2]),
                    "l": float(row[3]), "c": float(row[4]), "v": float(row[5]),
                    "confirm": confirm})
    return out


def last_closed_index(candles):
    """Index of the last fully-closed candle (confirm == '1')."""
    for i in range(len(candles) - 1, -1, -1):
        if candles[i].get("confirm") == "1":
            return i
    return len(candles) - 1


# ---------------------------------------------------------------- signals
def check_signal(inst_id, side, candles):
    """Evaluate the method on the last closed 15m candle. Returns signal or None."""
    idx = last_closed_index(candles)
    if idx < max(R.EMA_PERIOD, R.ATR_PERIOD, R.VOL_AVG_WINDOW):
        return None
    closes = [c["c"] for c in candles[:idx + 1]]
    ema21 = R.ema(closes)
    atr14 = R.atr(candles[:idx + 1])
    ev = R.evaluate(candles[:idx + 1], idx, side, ema21, atr14,
                    vol_mode="mult", avoid_on=True)
    if not ev["passed"]:
        return None
    # VARIAN SL 0.5ATR (bukan baseline): SL = EMA21 -/+ 0.5*ATR(14) 15M.
    lv = R.compute_levels_sl05atr(candles[:idx + 1], idx, side, ema21, atr14)
    if lv["risk"] <= 0 or lv["risk"] / lv["entry"] < 0.00001:
        return None  # degenerate-risk guard — sama seperti backtest grid
    base_lv = R.compute_levels(candles[:idx + 1], idx, side, ema21)
    sig_candle = candles[idx]
    # VARIAN B: TANPA TP — posisi tidak punya tp1/tp2; exit hanya via
    # SL atau sinyal berlawanan (lihat check_reversal_exit).
    return {
        "symbol": inst_id.replace("-USDT-SWAP", ""),
        "instId": inst_id,
        "direction": side,
        "entry": lv["entry"], "sl": lv["sl"],
        "risk": lv["risk"], "risk_pct": lv["risk_pct"],
        "sl_rule": "ema21-0.5atr",
        "atr14": atr14[idx],
        "sl_baseline": base_lv["sl"], "risk_baseline_pct": base_lv["risk_pct"],
        "signal_ts": sig_candle["ts"],
        "signal_time_wib": datetime.fromtimestamp(sig_candle["ts"] / 1000, WIB).strftime("%Y-%m-%d %H:%M"),
        "ema21": ema21[idx],
        "body_frac": ev["metrics"]["body_frac"],
        "wick_frac": ev["metrics"]["wick_frac"],
        "vol_ratio_prev": ev["metrics"].get("vol_ratio_prev"),
        "engulfing": ev["metrics"]["engulfing"],
        "range_atr_ratio": ev["metrics"].get("range_atr_ratio"),
        "ext_pct": ev["metrics"].get("ext_pct"),
    }


# ---------------------------------------------------------------- exit reversal (varian B)
def check_reversal_exit(candles, j, direction, ema21, atr14):
    """VARIAN B: True bila candle j adalah sinyal entry berlawanan yang
    qualified untuk posisi `direction` — replikasi persis opp_eval di
    exit_variants_backtest.py: R.evaluate arah berlawanan, vol_mode='mult',
    avoid_on=True, TANPA screening harian (simbol tidak harus masuk top-15,
    tanpa filter volume 24j). Dipanggil hanya untuk candle SETELAH fill."""
    opp_dir = "short" if direction == "long" else "long"
    ev = R.evaluate(candles, j, opp_dir, ema21, atr14,
                    vol_mode="mult", avoid_on=True)
    return ev["passed"]


# ---------------------------------------------------------------- dedup
def load_state():
    p = os.path.join(WORKDIR, "signals_state.json")
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return {}


def save_state(state):
    with open(os.path.join(WORKDIR, "signals_state.json"), "w") as f:
        json.dump(state, f, indent=1)


# ---------------------------------------------------------------- paper ledger
def load_ledger():
    p = os.path.join(WORKDIR, "paper_ledger.json")
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return {"created": wib_now().isoformat(), "positions": []}


def save_ledger(led):
    with open(os.path.join(WORKDIR, "paper_ledger.json"), "w") as f:
        json.dump(led, f, indent=1)


def paper_update(signals, events):
    """Update paper positions: add new signals as pending fills; check fills
    and SL/reversal/timeout closes using fresh candles. Returns updated ledger."""
    led = load_ledger()
    now_ms = int(time.time() * 1000)
    now = wib_now()

    # add new signals as pending paper positions
    for s in signals:
        pid = f"{s['symbol']}-{s['direction']}-{s['signal_ts']}"
        if any(p["id"] == pid for p in led["positions"]):
            continue
        led["positions"].append({
            "id": pid, "symbol": s["symbol"], "instId": s["instId"],
            "direction": s["direction"], "entry": s["entry"], "sl": s["sl"],
            "risk": s["risk"],  # VARIAN B: tanpa tp1/tp2
            "status": "pending_fill", "signal_ts": s["signal_ts"],
            "signal_time_wib": s["signal_time_wib"],
            "fill_ts": None, "close_ts": None, "close_price": None,
            "outcome_R": None, "close_reason": None,
        })
        events.append(f"PAPER OPEN (pending fill): {s['symbol']} {s['direction'].upper()} "
                      f"entry {s['entry']:.6g} SL {s['sl']:.6g} (tanpa TP — exit sinyal berlawanan) "
                      f"(signal {s['signal_time_wib']} WIB)")

    # update pending + open positions
    for p in led["positions"]:
        if p["status"] in ("closed", "expired"):
            continue
        candles = fetch_candles(p["instId"], limit=200)
        if p["status"] == "pending_fill":
            filled = None
            for c in candles:
                if c["ts"] <= p["signal_ts"]:
                    continue
                if p["direction"] == "long" and c["l"] <= p["entry"]:
                    filled = c
                    break
                if p["direction"] == "short" and c["h"] >= p["entry"]:
                    filled = c
                    break
            if filled:
                p["status"] = "open"
                p["fill_ts"] = filled["ts"]
                p["fill_time_wib"] = datetime.fromtimestamp(filled["ts"] / 1000, WIB).strftime("%Y-%m-%d %H:%M")
                events.append(f"PAPER FILLED: {p['symbol']} {p['direction'].upper()} "
                              f"@ {p['entry']:.6g} ({p['fill_time_wib']} WIB)")
            elif now_ms - p["signal_ts"] > FILL_WINDOW_HOURS * 3600 * 1000:
                p["status"] = "expired"
                events.append(f"PAPER EXPIRED (no fill in {FILL_WINDOW_HOURS}h): {p['symbol']} {p['direction'].upper()} "
                              f"entry {p['entry']:.6g}")
        if p["status"] == "open":
            # VARIAN B: cek SL intra-candle dulu (SL menang seri), lalu exit
            # sinyal berlawanan pada close — replikasi urutan simulate_exit
            # (exit_mode 'oppsig'). Hanya candle SETELAH fill yang dicek.
            closes = [c["c"] for c in candles]
            ema21 = R.ema(closes)
            atr14 = R.atr(candles)
            closed = None
            for j, c in enumerate(candles):
                if c["ts"] <= p["fill_ts"]:
                    continue
                if p["direction"] == "long":
                    sl_hit = c["l"] <= p["sl"]
                else:
                    sl_hit = c["h"] >= p["sl"]
                if sl_hit:
                    closed = (c, "sl", p["sl"], -1.0)
                    break
                if check_reversal_exit(candles, j, p["direction"], ema21, atr14):
                    signed = ((c["c"] - p["entry"]) / p["risk"]
                              if p["direction"] == "long"
                              else (p["entry"] - c["c"]) / p["risk"])
                    closed = (c, "reversal_oppsig", c["c"], round(signed, 4))
                    break
            if closed:
                c, reason, close_price, outcome = closed
                p["status"] = "closed"
                p["close_ts"] = c["ts"]
                p["close_time_wib"] = datetime.fromtimestamp(c["ts"] / 1000, WIB).strftime("%Y-%m-%d %H:%M")
                p["close_price"] = close_price
                p["outcome_R"] = outcome
                p["close_reason"] = reason
                events.append(f"PAPER CLOSED ({reason.upper()}): {p['symbol']} {p['direction'].upper()} "
                              f"@ {p['close_price']:.6g} outcome {p['outcome_R']:+.2f}R "
                              f"({p['close_time_wib']} WIB)")
            elif now_ms - p["fill_ts"] > POSITION_MAX_HOURS * 3600 * 1000:
                last = candles[-1]
                p["status"] = "closed"
                p["close_ts"] = last["ts"]
                p["close_time_wib"] = datetime.fromtimestamp(last["ts"] / 1000, WIB).strftime("%Y-%m-%d %H:%M")
                p["close_price"] = last["c"]
                signed = (last["c"] - p["entry"]) / p["risk"] if p["direction"] == "long" \
                    else (p["entry"] - last["c"]) / p["risk"]
                p["outcome_R"] = round(signed, 4)
                p["close_reason"] = "timeout_48h"
                events.append(f"PAPER CLOSED (timeout 48h): {p['symbol']} {p['direction'].upper()} "
                              f"@ {p['close_price']:.6g} outcome {p['outcome_R']:+.2f}R "
                              f"({p['close_time_wib']} WIB)")
    save_ledger(led)
    return led


def paper_stats(led):
    closed = [p for p in led["positions"] if p["status"] == "closed"]
    wins = [p for p in closed if p["outcome_R"] and p["outcome_R"] > 0]
    total_r = sum(p["outcome_R"] or 0 for p in closed)
    return {
        "total_positions": len(led["positions"]),
        "open": len([p for p in led["positions"] if p["status"] == "open"]),
        "pending": len([p for p in led["positions"] if p["status"] == "pending_fill"]),
        "closed": len(closed),
        "wins": len(wins),
        "win_rate": (len(wins) / len(closed) * 100) if closed else None,
        "total_R": round(total_r, 2),
        "avg_R": round(total_r / len(closed), 3) if closed else None,
    }


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paper", action="store_true", help="also update paper ledger")
    ap.add_argument("--top", type=int, default=15, help="top gainers/losers to check")
    args = ap.parse_args()

    now = wib_now()
    run_id = now.strftime("%Y%m%d-%H%M")
    print(f"[mk-scan-exitb] {now.strftime('%Y-%m-%d %H:%M WIB')} — universe + screening (SL EMA21-0.5ATR, exit sinyal berlawanan, tanpa TP)")

    coins, uni_src = load_universe()
    bases = okx_usdt_swap_bases()
    mapping = map_universe_to_okx(coins, bases)
    print(f"[mk-scan-exitb] universe top200 CoinGecko ({uni_src}): {len(coins)} coins, "
          f"{len(mapping)} have OKX USDT perps")
    watch = screen_watchlist(mapping, args.top)
    print(f"[mk-scan-exitb] watchlist: {len(watch)} symbols pass vol > $5M "
          f"(top {args.top} gainers + top {args.top} losers)")

    state = load_state()
    now_ms = int(time.time() * 1000)
    signals, checked = [], []
    for inst_id, row in sorted(watch.items()):
        try:
            candles = fetch_candles(inst_id)
        except Exception as e:  # noqa: BLE001
            print(f"[mk-scan-exitb] WARN {inst_id}: candles fetch failed: {e}")
            continue
        sig = check_signal(inst_id, row["side"], candles)
        checked.append({"instId": inst_id, "symbol": row["symbol"],
                        "side": row["side"], "chg_pct": round(row["chg_pct"], 2),
                        "vol24h": round(row["vol24h"]),
                        "signal": bool(sig)})
        if sig:
            key = f"{sig['symbol']}:{sig['direction']}"
            last_ts = state.get(key, 0)
            if now_ms - last_ts < DEDUP_HOURS * 3600 * 1000:
                print(f"[mk-scan-exitb] dedup skip {key} (signalled <4h ago)")
                continue
            state[key] = now_ms
            sig["chg_pct_24h"] = round(row["chg_pct"], 2)
            sig["vol24h"] = round(row["vol24h"])
            signals.append(sig)
    save_state(state)

    run = {"run_id": run_id, "time_wib": now.isoformat(), "universe_source":
           "CoinGecko top 200 (CMC proxy)", "data_source": "OKX USDT-SWAP (public)",
           "watchlist_n": len(watch), "checked": checked, "signals": signals}
    with open(os.path.join(RUNS, f"{run_id}.json"), "w") as f:
        json.dump(run, f, indent=1)

    md_lines = [f"# MK-Method varian B (exit sinyal berlawanan) signals — {now.strftime('%Y-%m-%d %H:%M WIB')}",
                "", f"Varian B: SL = EMA21 -/+ 0,5xATR(14), TANPA TP tetap — exit saat sinyal "
                f"berlawanan qualified (atau SL). "
                f"Universe: top 200 CoinGecko (OKX USDT perps: {len(mapping)}). "
                f"Watchlist: {len(watch)} (vol 24j > $5M). Checked: {len(checked)}.",
                ""]
    if signals:
        for s in signals:
            md_lines += [
                f"## {s['symbol']} — {s['direction'].upper()}",
                f"- Entry (limit): **{s['entry']:.6g}** | SL: **{s['sl']:.6g}** "
                f"| TP: tidak ada (exit sinyal berlawanan / SL)",
                f"- Risiko: {s['risk']:.6g} ({s['risk_pct']:.2f}% dari entry) | "
                f"24h: {s['chg_pct_24h']:+.2f}% | vol 24j: ${s['vol24h']:,}",
                f"- SL varian EMA21-/+0,5xATR(14) (ATR 15M {s['atr14']:.6g}); "
                f"baseline SL {s['sl_baseline']:.6g} (risiko {s['risk_baseline_pct']:.2f}%) — "
                f"SL varian lebih lebar "
                f"{(s['risk_pct'] / s['risk_baseline_pct'] if s['risk_baseline_pct'] > 0 else 0):.2f}x",
                f"- Sinyal: close 15M {s['signal_time_wib']} WIB; body {s['body_frac']:.0%}, "
                f"wick {s['wick_frac']:.0%}, vol {s['vol_ratio_prev']:.2f}x prev, "
                f"engulfing: {'ya' if s['engulfing'] else 'tidak'}, "
                f"range/ATR {s['range_atr_ratio']:.2f}, ext {s['ext_pct']:+.2%}",
                ""]
    else:
        md_lines.append("Tidak ada sinyal baru pada run ini.")
    with open(os.path.join(WORKDIR, f"signals-{now.strftime('%Y-%m-%d')}.md"), "a") as f:
        f.write("\n".join(md_lines) + "\n")

    events = []
    if args.paper:
        led = paper_update(signals, events)
        st = paper_stats(led)
        log = os.path.join(WORKDIR, f"paper-log-{now.strftime('%Y-%m-%d')}.md")
        with open(log, "a") as f:
            f.write(f"\n## Run {now.strftime('%H:%M WIB')}\n")
            for e in events:
                f.write(f"- {e}\n")
            if not events:
                f.write("- Tidak ada event paper baru.\n")
            f.write(f"- Stats: total {st['total_positions']} posisi | open {st['open']} | "
                    f"pending {st['pending']} | closed {st['closed']} | "
                    f"win rate {st['win_rate'] if st['win_rate'] is not None else '-'}% | "
                    f"total {st['total_R']}R | avg {st['avg_R']}R\n")
        print(f"[mk-scan-exitb] PAPER stats: {st}")

    print(f"[mk-scan-exitb] DONE: {len(signals)} sinyal baru dari {len(checked)} simbol dicek")
    for s in signals:
        print(f"  SIGNAL {s['symbol']} {s['direction'].upper()} entry {s['entry']:.6g} "
              f"SL {s['sl']:.6g} (tanpa TP — exit sinyal berlawanan) "
              f"(risk {s['risk_pct']:.2f}%)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
