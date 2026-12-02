#!/usr/bin/env python3
"""mkbijaksana DAILY-method scanner (live) + paper-trading forward test.

Method #2: "Tips trading buat karyawan" (post @mkbijaksana 2118663473454289118).
Spot only, LONG only, DAILY timeframe. Buy a daily bullish engulfing candle;
SL below the engulfing candle's low; close at 2x risk; no position cap (bot adaptation).
Check once a day after the daily close (07:00 WIB = 00:00 UTC).

Data sources (all PUBLIC, no API keys, no trading):
  - Universe top 200 by market cap: CoinGecko /coins/markets (free, no key).
    CMC has no keyless route, so CoinGecko is used as the CMC proxy.
  - Live daily candles: OKX SPOT (Binance public API is geo-blocked from this
    VM; OKX spot is the faithful instrument for this spot-only method:
    498 USDT spot pairs, 1Dutc candles aligned to 00:00 UTC = 07:00 WIB).
    NOTE (bug fix 23 Nov 2026): plain OKX bar=1D aligns to 00:00 UTC+8
    (close 23:00 WIB) — the WRONG day boundary. Always use bar=1Dutc.
  - Backtest uses the same source (OKX spot history-candles 1Dutc).

Rules: see daily_rules.py (METHOD-PLAN.md is the authority).

Usage:
  python3 daily_scan.py           # scan only, print summary
  python3 daily_scan.py --paper   # scan + update paper ledger + daily log

Outputs (workdir):
  runs/<YYYYMMDD-HHMM>.json   full run record
  signals-<YYYY-MM-DD>.md     human-readable signals of the day
  signals_state.json          dedup state (token, 24h window)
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
import daily_rules as R

WORKDIR = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(WORKDIR, "data")
RUNS = os.path.join(WORKDIR, "runs")
WIB = timezone(timedelta(hours=7))

COINGECKO_URL = ("https://api.coingecko.com/api/v3/coins/markets"
                 "?vs_currency=usd&order=market_cap_desc&per_page=200&page=1"
                 "&sparkline=false")
OKX_INST_URL = "https://www.okx.com/api/v5/public/instruments?instType=SPOT"
OKX_CANDLES_URL = "https://www.okx.com/api/v5/market/candles"

DEDUP_HOURS = 24
FILL_WINDOW_HOURS = 24
POSITION_MAX_DAYS = 14
MAX_SIGNALS_PER_DAY = None  # no cap per day (bot adaptation, Melatix 23 Nov 22:26 WIB)
REQUEST_SLEEP = 0.12   # pacing for OKX public rate limits


def wib_now():
    return datetime.now(WIB)


def http_get(url, params=None, timeout=20, retries=2):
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
    try:
        data = http_get(COINGECKO_URL)
        coins = [{"id": c["id"], "symbol": c["symbol"].upper(),
                  "name": c["name"], "rank": c["market_cap_rank"]}
                 for c in data if c.get("market_cap_rank")]
    except Exception:
        # fall back to the sibling method's cached universe (same source)
        sib = os.path.join(WORKDIR, "..", "mk-method", "data", "universe.json")
        if os.path.exists(sib):
            with open(sib) as f:
                cached = json.load(f)
            return cached["coins"], "sibling-cache"
        raise
    with open(path, "w") as f:
        json.dump({"fetched_at": time.time(), "source": "CoinGecko /coins/markets (CMC proxy)",
                   "coins": coins}, f, indent=1)
    return coins, "live"


def okx_usdt_spot_bases():
    data = http_get(OKX_INST_URL)
    bases = set()
    for inst in data.get("data", []):
        inst_id = inst.get("instId", "")
        if inst_id.endswith("-USDT"):
            bases.add(inst_id.split("-")[0])
    return bases


def map_universe_to_okx(coins, bases):
    """Return {SYMBOL: instId} for top-200 coins that have an OKX USDT spot pair."""
    out = {}
    for c in coins:
        sym = c["symbol"]
        if sym in bases:
            out[sym] = f"{sym}-USDT"
    return out


# ---------------------------------------------------------------- candles
def fetch_candles(inst_id, limit=60):
    """OKX daily candles, chronological. Returns list of {ts,o,h,l,c,v,confirm}."""
    # bar=1Dutc: candles open 00:00 UTC = 07:00 WIB (the method's daily close).
    # Plain bar=1D opens 16:00 UTC (00:00 UTC+8) — WRONG boundary, see METHOD-PLAN.md §3.2.
    data = http_get(OKX_CANDLES_URL, params={"instId": inst_id, "bar": "1Dutc",
                                             "limit": str(limit)})
    raw = data.get("data", [])
    out = []
    for row in reversed(raw):  # API returns newest first
        out.append({"ts": int(row[0]), "o": float(row[1]), "h": float(row[2]),
                    "l": float(row[3]), "c": float(row[4]), "v": float(row[5]),
                    "confirm": row[8]})
    return out


def last_closed_index(candles):
    """Index of the last fully-closed candle (confirm == '1')."""
    for i in range(len(candles) - 1, -1, -1):
        if candles[i].get("confirm") == "1":
            return i
    return len(candles) - 1


def check_signal(inst_id, candles):
    """Evaluate the daily method on the last closed daily candle."""
    idx = last_closed_index(candles)
    if idx < 1:
        return None
    ev = R.evaluate(candles[:idx + 1], idx, engulfing_mode="strict")
    if not ev:
        return None
    lv = R.compute_levels(candles[idx], tp_mult=2.0, sl_buffer=0.0)
    sig_candle = candles[idx]
    return {
        "symbol": inst_id.replace("-USDT", ""),
        "instId": inst_id,
        "direction": "long",
        "entry": lv["entry"], "sl": lv["sl"], "tp": lv["tp"],
        "risk": lv["risk"], "risk_pct": lv["risk_pct"],
        "signal_ts": sig_candle["ts"],
        "signal_date_wib": datetime.fromtimestamp(sig_candle["ts"] / 1000, WIB).strftime("%Y-%m-%d"),
        "body_ratio": ev["metrics"]["body_ratio"],
        "prev_body": ev["metrics"]["prev_body"],
        "cur_body": ev["metrics"]["cur_body"],
    }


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


def open_position_count(led):
    return len([p for p in led["positions"] if p["status"] == "open"])


def paper_update(signals, events):
    """Update paper positions: add new signals as pending fills (no position
    cap — the human max-2 rule does not apply to the bot); check fills and
    TP/SL/timeout closes using fresh candles."""
    led = load_ledger()
    now_ms = int(time.time() * 1000)
    now = wib_now()

    # add new signals as pending paper positions (no position cap)
    for s in signals:
        pid = f"{s['symbol']}-long-{s['signal_ts']}"
        if any(p["id"] == pid for p in led["positions"]):
            continue
        if R.MAX_POSITIONS is not None and open_position_count(led) >= R.MAX_POSITIONS:
            events.append(f"PAPER SKIP (batas posisi tercapai): {s['symbol']} LONG "
                          f"entry {s['entry']:.6g}")
            continue
        led["positions"].append({
            "id": pid, "symbol": s["symbol"], "instId": s["instId"],
            "direction": "long", "entry": s["entry"], "sl": s["sl"],
            "tp": s["tp"], "risk": s["risk"],
            "status": "pending_fill", "signal_ts": s["signal_ts"],
            "signal_date_wib": s["signal_date_wib"],
            "fill_ts": None, "close_ts": None, "close_price": None,
            "outcome_R": None, "close_reason": None,
        })
        events.append(f"PAPER OPEN (pending fill): {s['symbol']} LONG "
                      f"entry {s['entry']:.6g} SL {s['sl']:.6g} TP(2R) {s['tp']:.6g} "
                      f"(sinyal {s['signal_date_wib']})")

    # update pending + open positions
    for p in led["positions"]:
        if p["status"] in ("closed", "expired"):
            continue
        try:
            candles = fetch_candles(p["instId"], limit=60)
        except Exception as e:  # noqa: BLE001
            events.append(f"PAPER WARN {p['symbol']}: candles fetch failed: {e}")
            continue
        time.sleep(REQUEST_SLEEP)
        if p["status"] == "pending_fill":
            filled = None
            for c in candles:
                if c["ts"] <= p["signal_ts"]:
                    continue
                if c["l"] <= p["entry"]:
                    filled = c
                    break
            if filled:
                p["status"] = "open"
                p["fill_ts"] = filled["ts"]
                p["fill_date_wib"] = datetime.fromtimestamp(filled["ts"] / 1000, WIB).strftime("%Y-%m-%d")
                events.append(f"PAPER FILLED: {p['symbol']} LONG @ {p['entry']:.6g} "
                              f"({p['fill_date_wib']})")
            elif now_ms - p["signal_ts"] > FILL_WINDOW_HOURS * 3600 * 1000:
                p["status"] = "expired"
                events.append(f"PAPER EXPIRED (no fill in 24h): {p['symbol']} LONG "
                              f"entry {p['entry']:.6g}")
        if p["status"] == "open":
            closed = None
            for c in candles:
                if c["ts"] <= p["fill_ts"]:
                    continue
                sl_hit = c["l"] <= p["sl"]
                tp_hit = c["h"] >= p["tp"]
                if sl_hit and tp_hit:
                    closed = (c, "sl")  # conservative: SL wins on same candle
                    break
                if sl_hit:
                    closed = (c, "sl")
                    break
                if tp_hit:
                    closed = (c, "tp")
                    break
            if closed:
                c, reason = closed
                p["status"] = "closed"
                p["close_ts"] = c["ts"]
                p["close_date_wib"] = datetime.fromtimestamp(c["ts"] / 1000, WIB).strftime("%Y-%m-%d")
                p["close_price"] = p["sl"] if reason == "sl" else p["tp"]
                p["outcome_R"] = -1.0 if reason == "sl" else 2.0
                p["close_reason"] = reason
                events.append(f"PAPER CLOSED ({reason.upper()}): {p['symbol']} LONG "
                              f"@ {p['close_price']:.6g} outcome {p['outcome_R']:+.2f}R "
                              f"({p['close_date_wib']})")
            elif now_ms - p["fill_ts"] > POSITION_MAX_DAYS * 24 * 3600 * 1000:
                last = candles[-1]
                p["status"] = "closed"
                p["close_ts"] = last["ts"]
                p["close_date_wib"] = datetime.fromtimestamp(last["ts"] / 1000, WIB).strftime("%Y-%m-%d")
                p["close_price"] = last["c"]
                signed = (last["c"] - p["entry"]) / p["risk"]
                p["outcome_R"] = round(signed, 4)
                p["close_reason"] = "timeout_14d"
                events.append(f"PAPER CLOSED (timeout 14d): {p['symbol']} LONG "
                              f"@ {p['close_price']:.6g} outcome {p['outcome_R']:+.2f}R "
                              f"({p['close_date_wib']})")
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
    args = ap.parse_args()

    os.makedirs(DATA, exist_ok=True)
    os.makedirs(RUNS, exist_ok=True)
    now = wib_now()
    run_id = now.strftime("%Y%m%d-%H%M")
    print(f"[daily-scan] {now.strftime('%Y-%m-%d %H:%M WIB')} — universe + daily engulfing check")

    coins, uni_src = load_universe()
    bases = okx_usdt_spot_bases()
    mapping = map_universe_to_okx(coins, bases)
    print(f"[daily-scan] universe top200 CoinGecko ({uni_src}): {len(coins)} coins, "
          f"{len(mapping)} have OKX USDT spot pairs")

    state = load_state()
    now_ms = int(time.time() * 1000)
    candidates, checked = [], 0
    for inst_id in sorted(mapping.values()):
        try:
            candles = fetch_candles(inst_id, limit=30)
        except Exception as e:  # noqa: BLE001
            print(f"[daily-scan] WARN {inst_id}: candles fetch failed: {e}")
            continue
        time.sleep(REQUEST_SLEEP)
        checked += 1
        sig = check_signal(inst_id, candles)
        if sig:
            candidates.append(sig)
    candidates.sort(key=lambda s: s["body_ratio"], reverse=True)

    signals = []
    for sig in candidates:
        key = sig["symbol"]
        last_ts = state.get(key, 0)
        if now_ms - last_ts < DEDUP_HOURS * 3600 * 1000:
            print(f"[daily-scan] dedup skip {key} (signalled <24h ago)")
            continue
        state[key] = now_ms
        signals.append(sig)
        if MAX_SIGNALS_PER_DAY is not None and len(signals) >= MAX_SIGNALS_PER_DAY:
            break
    save_state(state)

    run = {"run_id": run_id, "time_wib": now.isoformat(),
           "universe_source": "CoinGecko top 200 (CMC proxy)",
           "data_source": "OKX USDT SPOT 1Dutc (public)",
           "checked": checked, "candidates": len(candidates), "signals": signals}
    with open(os.path.join(RUNS, f"{run_id}.json"), "w") as f:
        json.dump(run, f, indent=1)

    md_lines = [f"# MK-Daily signals — {now.strftime('%Y-%m-%d %H:%M WIB')}",
                "", f"Universe: top 200 CoinGecko (OKX USDT spot: {len(mapping)}). "
                f"Checked: {checked} daily candles. Candidates (strict engulfing): {len(candidates)}.",
                ""]
    if signals:
        for s in signals:
            md_lines += [
                f"## {s['symbol']} — LONG (spot)",
                f"- Entry (buy): **{s['entry']:.6g}** | SL: **{s['sl']:.6g}** "
                f"| TP (2R): **{s['tp']:.6g}**",
                f"- Risiko: {s['risk']:.6g} ({s['risk_pct']:.2f}% dari entry) | "
                f"body ratio: {s['body_ratio']:.2f}x | sinyal {s['signal_date_wib']}",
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
        print(f"[daily-scan] PAPER stats: {st}")

    print(f"[daily-scan] DONE: {len(signals)} sinyal baru dari {checked} simbol dicek "
          f"({len(candidates)} kandidat engulfing)")
    for s in signals:
        print(f"  SIGNAL {s['symbol']} LONG entry {s['entry']:.6g} "
              f"SL {s['sl']:.6g} TP {s['tp']:.6g} (risk {s['risk_pct']:.2f}%, "
              f"body ratio {s['body_ratio']:.2f}x)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
