#!/usr/bin/env python3
"""Own-method v2 scanner (live) + paper ledger — exit module D2.

Entry / screening / SL / sizing are IDENTICAL to own-method v1.1
("Brio Top-Down Confluence"); only the exit module differs (D2, the
selected v2 variant — see BACKTEST-REPORT.md §7):
  - TP1 = entry + 1.5R closes 50%; remaining SL -> breakeven.
  - Remainder exits on 15M close retracing to Fib 0.618 of
    entry -> running extreme since entry, OR at TP2 (Fib ext 161.8%
    of the H4 leg) if hit first, OR at SL-breakeven, OR at the
    7-day timeout. Same-candle order (conservative): SL-BE, TP2,
    retrace.

Data sources (all PUBLIC, no API keys, no trading):
  - Universe: OKX USDT perpetual swaps, top 100 by 24h quote volume.
  - Candles: OKX public /market/candles — 1d (300), 4h (300), 1h (100),
    15m (paged to ~700) per symbol.
  - Binance public API is geo-blocked from this VM; OKX is the closest
    equivalent (USDT perps). Backtest used genuine Binance klines.

Rules: see ../own-method/own_rules.py (METHOD-PLAN.md is the authority)
and BACKTEST-REPORT.md for the D2 exit module.

Usage:
  python3 own_method_v2_scan.py            # scan only, print summary
  python3 own_method_v2_scan.py --paper    # scan + update paper ledger + daily log

Outputs (workdir):
  signals-<YYYY-MM-DD>.md     human-readable signals of the day
  signals_state.json          dedup state (symbol+direction, 4h window)
  paper_ledger.json           paper positions (with --paper; D2 exits)
  paper-log-<YYYY-MM-DD>.md   paper events + running stats (with --paper)

Backtest status (honest): v2 = D2, OOS Jan-Okt 2025 avg +0.019R
(PF 1.034, n=31) vs v1.1 CORRECTED OOS -0.001R (PF 0.999) — D2 is NOT
proven better than v1.1; it is registered as a comparator, not an
improvement. Forward test is the real validation.

This scanner NEVER opens a Space position by itself — it only writes
files. Registering a method / opening paper positions in the Space is a
separate (parent) step.
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone

import requests

V1DIR = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "own-method"))
sys.path.insert(0, V1DIR)
import own_rules as R

WORKDIR = os.path.dirname(os.path.abspath(__file__))
WIB = timezone(timedelta(hours=7))

OKX_TICK_URL = "https://www.okx.com/api/v5/market/tickers?instType=SWAP"
OKX_CANDLES_URL = "https://www.okx.com/api/v5/market/candles"

TOP_N = 100
DEDUP_HOURS = 4
FILL_WINDOW_HOURS = 1
TIMEOUT_HOURS = 7 * 24
RETRACE_FIB = 0.618  # D2
EXIT_VARIANT = "D2"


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
def top100_by_volume():
    """Top-100 USDT-SWAP instruments by 24h quote volume."""
    data = http_get(OKX_TICK_URL)
    rows = []
    for t in data.get("data", []):
        inst_id = t.get("instId", "")
        if not inst_id.endswith("-USDT-SWAP"):
            continue
        try:
            last = float(t["last"])
            quote_vol = t.get("volCcyQuote24h")
            if quote_vol is not None:
                vol24h = float(quote_vol)
            else:  # fallback: base-coin volume x price
                vol24h = float(t["volCcy24h"]) * last
            rows.append({"symbol": inst_id.split("-")[0], "instId": inst_id,
                         "last": last, "vol24h": vol24h})
        except (KeyError, ValueError, TypeError):
            continue
    rows.sort(key=lambda r: r["vol24h"], reverse=True)
    return rows[:TOP_N]


# ---------------------------------------------------------------- candles
def fetch_candles(inst_id, bar, limit_total=300):
    """OKX candles, chronological, closed candles only.
    Pages with `before` when limit_total > 300 (OKX max per page)."""
    out = []
    before = None
    while len(out) < limit_total:
        params = {"instId": inst_id, "bar": bar,
                  "limit": str(min(300, limit_total - len(out)))}
        if before:
            params["before"] = str(before)
        data = http_get(OKX_CANDLES_URL, params=params)
        if data.get("code") != "0":
            raise RuntimeError(
                f"OKX candles error code={data.get('code')} "
                f"msg={data.get('msg')} bar={bar} inst={inst_id}")
        raw = data.get("data", [])
        if not raw:
            break
        page = []
        for row in reversed(raw):  # API returns newest first
            page.append({"ts": int(row[0]), "o": float(row[1]),
                         "h": float(row[2]), "l": float(row[3]),
                         "c": float(row[4]), "v": float(row[5]),
                         "confirm": row[8]})
        out = page + out
        before = raw[-1][0]  # oldest ts of this page (ms, as string)
        if len(raw) < 300:
            break
    # drop the still-forming candle, dedupe, sort
    out = [c for c in out if c.get("confirm") == "1"]
    seen, res = set(), []
    for c in sorted(out, key=lambda x: x["ts"]):
        if c["ts"] not in seen:
            seen.add(c["ts"])
            res.append(c)
    return res


# ---------------------------------------------------------------- signals
def check_signal(symbol, inst_id):
    """Evaluate v1.1 entry rules on the latest closed candles (identical
    to own-method v1 scanner). Returns signal dict or None, plus diag."""
    diag = {"symbol": symbol}
    d1 = fetch_candles(inst_id, "1D", 300)
    h4 = fetch_candles(inst_id, "4H", 300)
    h1 = fetch_candles(inst_id, "1H", 100)
    c15 = fetch_candles(inst_id, "15m", 700)
    if len(d1) < R.EMA200_PERIOD + 5 or len(h4) < 60 or len(c15) < 30:
        diag["reason"] = "not_enough_candles"
        return None, diag
    ema200 = R.ema([c["c"] for c in d1], R.EMA200_PERIOD)
    sw_d1 = R.swing_fractals(d1)
    bias = R.daily_bias(d1, ema200, sw_d1, len(d1) - 1)
    diag["bias"] = bias
    if bias is None:
        diag["reason"] = "no_bias"
        return None, diag
    ema50_h4 = R.ema([c["c"] for c in h4], R.EMA50_PERIOD)
    atr_h4 = R.atr(h4)
    sw_h4 = R.swing_fractals(h4)
    fvg_h4 = R.find_fvgs(h4)
    zone = R.build_zone(h4, sw_h4, fvg_h4, ema50_h4, atr_h4,
                        len(h4) - 1, bias)
    if zone is None:
        diag["reason"] = "no_zone"
        return None, diag
    diag["zone"] = {"lo": zone["zone_lo"], "hi": zone["zone_hi"],
                    "leg_lo": zone["leg_lo"], "leg_hi": zone["leg_hi"]}
    if R.zone_invalidated(zone, h4, len(h4) - 1):
        diag["reason"] = "zone_invalidated"
        return None, diag
    score, detail = R.score_zone(zone, h4, sw_h4, fvg_h4, ema50_h4,
                                 atr_h4, len(h4) - 1)
    zone["score"], zone["score_detail"] = score, detail
    diag["score"] = score
    diag["score_detail"] = detail
    if score < R.SCORE_MIN:
        diag["reason"] = f"score_{score}_lt_{R.SCORE_MIN}"
        return None, diag
    # 15M touch of the zone since the leg formed
    touched = any(
        (c["l"] <= zone["zone_hi"] if bias == "long"
         else c["h"] >= zone["zone_lo"])
        for c in c15 if c["ts"] >= zone["leg_formed_ts"])
    diag["touched"] = touched
    if not touched:
        diag["reason"] = "not_touched"
        return None, diag
    i15 = len(c15) - 1
    sw_15 = R.swing_fractals(c15)
    res = R.choch_and_reversal(c15, sw_15, i15, bias)
    diag["choch"] = res["choch"]
    diag["reversal"] = res["reversal"]
    diag["vol_ratio"] = res["vol_ratio"]
    if not res["passed"]:
        diag["reason"] = "no_choch_reversal_volume"
        return None, diag
    atr_h1 = R.atr(h1)
    atr1h = atr_h1[-1]
    if atr1h is None:
        diag["reason"] = "no_atr1h"
        return None, diag
    if bias == "long":
        pb_low = min(c["l"] for c in h4[zone["leg_hi_i"]:])
    else:
        pb_low = max(c["h"] for c in h4[zone["leg_lo_i"]:])
    lv = R.compute_levels(zone, pb_low, c15[i15]["c"], atr1h, bias)
    if lv["risk"] <= 0:
        diag["reason"] = "bad_risk"
        return None, diag
    sig = {"symbol": symbol, "instId": inst_id, "direction": bias,
           "entry": lv["entry"], "sl": lv["sl"], "tp1": lv["tp1"],
           "tp2": lv["tp2"], "risk": lv["risk"],
           "risk_pct": lv["risk_pct"], "rr_tp2": lv["rr_tp2"],
           "score": score, "score_detail": detail,
           "zone_lo": zone["zone_lo"], "zone_hi": zone["zone_hi"],
           "leg_lo": zone["leg_lo"], "leg_hi": zone["leg_hi"],
           "pullback_low": pb_low, "atr1h": atr1h,
           "signal_ts": c15[i15]["ts"],
           "signal_time_wib": datetime.fromtimestamp(
               c15[i15]["ts"] / 1000, WIB).strftime("%Y-%m-%d %H:%M"),
           "choch": True, "reversal": res["reversal"],
           "vol_ratio": res["vol_ratio"],
           "exit_variant": EXIT_VARIANT,
           "retrace_fib": RETRACE_FIB}
    return sig, diag


# ---------------------------------------------------------------- state
def load_state():
    p = os.path.join(WORKDIR, "signals_state.json")
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return {}


def save_state(state):
    with open(os.path.join(WORKDIR, "signals_state.json"), "w") as f:
        json.dump(state, f, indent=1)


# ---------------------------------------------------------------- paper ledger (D2 exits)
def load_ledger():
    p = os.path.join(WORKDIR, "paper_ledger.json")
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return {"method": "own-method v2 (D2) — Brio Top-Down Confluence, "
                      "exit retrace Fib 0.618",
            "exit_variant": EXIT_VARIANT,
            "created": wib_now().isoformat(), "positions": []}


def save_ledger(led):
    with open(os.path.join(WORKDIR, "paper_ledger.json"), "w") as f:
        json.dump(led, f, indent=1)


def _signed(price, p):
    return ((price - p["entry"]) / p["risk"] if p["direction"] == "long"
            else (p["entry"] - price) / p["risk"])


def _retrace_level(p):
    peak = p["peak"]
    if p["direction"] == "long":
        return peak - RETRACE_FIB * (peak - p["entry"])
    return peak + RETRACE_FIB * (p["entry"] - peak)


def paper_update(signals, events):
    """Add new signals as pending paper positions; update pending/open
    positions with fresh 15M candles under the D2 exit module:
    TP1 1.5R closes 50%, remainder SL->BE, then TP2 (Fib 161.8%) /
    retrace Fib 0.618 / SL-BE / 7-day timeout. Same-candle order
    (conservative): SL-BE, TP2, retrace — mirrors v2_backtest.sim_D."""
    led = load_ledger()
    now_ms = int(time.time() * 1000)

    for s in signals:
        pid = f"{s['symbol']}-{s['direction']}-{s['signal_ts']}"
        if any(p["id"] == pid for p in led["positions"]):
            continue
        led["positions"].append({
            "id": pid, "symbol": s["symbol"], "instId": s["instId"],
            "direction": s["direction"], "entry": s["entry"], "sl": s["sl"],
            "tp1": s["tp1"], "tp2": s["tp2"], "risk": s["risk"],
            "score": s["score"], "exit_variant": EXIT_VARIANT,
            "retrace_fib": RETRACE_FIB,
            "status": "pending_fill", "signal_ts": s["signal_ts"],
            "signal_time_wib": s["signal_time_wib"],
            "fill_ts": None, "tp1_hit": False, "tp1_ts": None,
            "peak": s["entry"],
            "close_ts": None, "close_price": None,
            "outcome_R": None, "close_reason": None,
        })
        events.append(f"PAPER OPEN (pending fill, exit D2): {s['symbol']} "
                      f"{s['direction'].upper()} entry {s['entry']:.6g} "
                      f"SL {s['sl']:.6g} TP1 {s['tp1']:.6g} "
                      f"TP2 {s['tp2']:.6g} (skor {s['score']}/5, sinyal "
                      f"{s['signal_time_wib']} WIB)")

    for p in led["positions"]:
        if p["status"] in ("closed", "expired"):
            continue
        try:
            candles = fetch_candles(p["instId"], "15m", 700)
        except Exception as e:  # noqa: BLE001
            events.append(f"WARN {p['symbol']}: candles gagal diambil: {e}")
            continue
        d = p["direction"]

        def close_pos(c, reason, outcome, level=None):
            p["status"] = "closed"
            p["close_ts"] = c["ts"]
            p["close_time_wib"] = datetime.fromtimestamp(
                c["ts"] / 1000, WIB).strftime("%Y-%m-%d %H:%M")
            p["close_price"] = c["c"]
            p["close_level"] = level
            p["outcome_R"] = outcome
            p["close_reason"] = reason
            events.append(f"PAPER CLOSED ({reason.upper()}): {p['symbol']} "
                          f"{d.upper()} outcome {outcome:+.2f}R "
                          f"({p['close_time_wib']} WIB)")

        if p["status"] == "pending_fill":
            filled = None
            for c in candles:
                if c["ts"] <= p["signal_ts"]:
                    continue
                if d == "long" and c["l"] <= p["entry"]:
                    filled = c
                    break
                if d == "short" and c["h"] >= p["entry"]:
                    filled = c
                    break
            if filled:
                p["status"] = "open"
                p["fill_ts"] = filled["ts"]
                p["fill_time_wib"] = datetime.fromtimestamp(
                    filled["ts"] / 1000, WIB).strftime("%Y-%m-%d %H:%M")
                events.append(f"PAPER FILLED: {p['symbol']} {d.upper()} "
                              f"@ {p['entry']:.6g} ({p['fill_time_wib']} WIB)")
            elif now_ms - p["signal_ts"] > FILL_WINDOW_HOURS * 3600 * 1000:
                p["status"] = "expired"
                events.append(f"PAPER EXPIRED (no fill in {FILL_WINDOW_HOURS}h): "
                              f"{p['symbol']} {d.upper()} entry {p['entry']:.6g}")
        if p["status"] != "open":
            continue

        # D2 exit simulation over candles since the signal (peak tracks
        # from the signal candle; exit checks only after the fill).
        # Returns True when the position closed in this run.
        def remainder_checks(c, first_r):
            if d == "long":
                be = c["l"] <= p["entry"]
                tp2 = c["h"] >= p["tp2"]
            else:
                be = c["h"] >= p["entry"]
                tp2 = c["l"] <= p["tp2"]
            if be:
                close_pos(c, "tp1_sl_be", first_r)
                return True
            if tp2:
                r2 = abs(p["tp2"] - p["entry"]) / p["risk"]
                close_pos(c, "tp1_tp2", round(first_r + 0.5 * r2, 4),
                          level=p["tp2"])
                return True
            rl = _retrace_level(p)
            if (c["c"] <= rl if d == "long" else c["c"] >= rl):
                close_pos(c, "tp1_retrace",
                          round(first_r + 0.5 * _signed(c["c"], p), 4),
                          level=rl)
                return True
            if c["ts"] - p["fill_ts"] > TIMEOUT_HOURS * 3600 * 1000:
                close_pos(c, "tp1_timeout",
                          round(first_r + 0.5 * _signed(c["c"], p), 4))
                return True
            return False

        for c in candles:
            if c["ts"] <= p["signal_ts"]:
                continue
            # running extreme since entry (signal candle included)
            if d == "long":
                p["peak"] = max(p["peak"], c["h"])
            else:
                p["peak"] = min(p["peak"], c["l"])
            if c["ts"] <= p["fill_ts"]:
                continue
            if not p["tp1_hit"]:
                sl_hit = (c["l"] <= p["sl"] if d == "long"
                          else c["h"] >= p["sl"])
                tp_hit = (c["h"] >= p["tp1"] if d == "long"
                          else c["l"] <= p["tp1"])
                if sl_hit:
                    close_pos(c, "sl", -1.0, level=p["sl"])
                    break
                if tp_hit:
                    p["tp1_hit"] = True
                    p["tp1_ts"] = c["ts"]
                    p["sl"] = p["entry"]  # breakeven
                    events.append(f"PAPER TP1 (+1.5R, 50% tutup): {p['symbol']} "
                                  f"{d.upper()} @ {p['tp1']:.6g} — sisa SL->BE, "
                                  f"exit D2 (retrace Fib 0.618 / TP2)")
                    if remainder_checks(c, 0.75):
                        break
                    continue
                if c["ts"] - p["fill_ts"] > TIMEOUT_HOURS * 3600 * 1000:
                    close_pos(c, "timeout",
                              round(_signed(c["c"], p), 4))
                    break
            else:
                if c["ts"] <= p["tp1_ts"]:
                    continue
                if remainder_checks(c, 0.75):
                    break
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

    now = wib_now()
    print(f"[own-scan-v2] {now.strftime('%Y-%m-%d %H:%M WIB')} — top-100 OKX by volume 24j")
    watch = top100_by_volume()
    print(f"[own-scan-v2] universe: {len(watch)} USDT perps")

    state = load_state()
    now_ms = int(time.time() * 1000)
    signals, checked = [], []
    for row in watch:
        try:
            sig, diag = check_signal(row["symbol"], row["instId"])
        except Exception as e:  # noqa: BLE001
            print(f"[own-scan-v2] WARN {row['instId']}: {e}")
            checked.append({"symbol": row["symbol"], "signal": False,
                            "reason": f"error: {e}"})
            continue
        checked.append({"symbol": row["symbol"], "signal": bool(sig),
                        "bias": diag.get("bias"), "score": diag.get("score"),
                        "reason": diag.get("reason")})
        if sig:
            key = f"{sig['symbol']}:{sig['direction']}"
            if now_ms - state.get(key, 0) < DEDUP_HOURS * 3600 * 1000:
                print(f"[own-scan-v2] dedup skip {key} (signalled <4h ago)")
                continue
            state[key] = now_ms
            sig["vol24h"] = round(row["vol24h"])
            signals.append(sig)
    save_state(state)

    md_lines = [f"# Own-Method v2 (D2) signals — {now.strftime('%Y-%m-%d %H:%M WIB')}",
                "",
                f"Universe: top-100 OKX USDT perps by volume 24j. Dicek: {len(checked)}.",
                f"CATATAN: backtest v2 25 Nov 2026 — D2 OOS avg +0,019R, PF 1,034 "
                f"(n=31) vs v1.1 TERKOREKSI OOS −0,001R. D2 TIDAK terbukti lebih "
                f"baik dari v1.1; ini pembanding forward test, bukan sinyal "
                f"yang terbukti profit. Paper/ledger saja.",
                ""]
    if signals:
        for s in signals:
            md_lines += [
                f"## {s['symbol']} — {s['direction'].upper()} (skor {s['score']}/5)",
                f"- Entry (limit): **{s['entry']:.6g}** | SL: **{s['sl']:.6g}** "
                f"| TP1 (1,5R): **{s['tp1']:.6g}** | TP2 (Fib 161,8%): **{s['tp2']:.6g}** "
                f"(RR TP2: {s['rr_tp2']:.2f}R)",
                f"- Exit D2: sisa 50% keluar di retrace Fib 0,618 dari "
                f"entry→extreme, atau TP2, atau SL-BE (setelah TP1).",
                f"- Risiko: {s['risk']:.6g} ({s['risk_pct']:.2f}% dari entry) | "
                f"zona H4: {s['zone_lo']:.6g}–{s['zone_hi']:.6g} | "
                f"leg: {s['leg_lo']:.6g}→{s['leg_hi']:.6g} | vol 24j: ${s['vol24h']:,}",
                f"- Sinyal: close 15M {s['signal_time_wib']} WIB; "
                f"reversal: {s['reversal']}, vol {s['vol_ratio']:.2f}x prev; "
                f"konfluensi: {s['score_detail']}",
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
            f.write(f"\n## Run {now.strftime('%H:%M WIB')} (exit D2)\n")
            for e in events:
                f.write(f"- {e}\n")
            if not events:
                f.write("- Tidak ada event paper baru.\n")
            f.write(f"- Stats: total {st['total_positions']} posisi | open {st['open']} | "
                    f"pending {st['pending']} | closed {st['closed']} | "
                    f"win rate {st['win_rate'] if st['win_rate'] is not None else '-'}% | "
                    f"total {st['total_R']}R | avg {st['avg_R']}R\n")
        print(f"[own-scan-v2] PAPER stats: {st}")

    print(f"[own-scan-v2] DONE: {len(signals)} sinyal baru dari {len(checked)} simbol dicek")
    for s in signals:
        print(f"  SIGNAL {s['symbol']} {s['direction'].upper()} entry {s['entry']:.6g} "
              f"SL {s['sl']:.6g} TP1 {s['tp1']:.6g} TP2 {s['tp2']:.6g} "
              f"(skor {s['score']}/5, exit D2)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
