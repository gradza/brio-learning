#!/usr/bin/env python3
"""Brio Trade Advisor — CLI rekomendasi entry+exit (MVP, Fase 1).

Rekomendasi + paper ledger SAJA. TIDAK ada live trading, API key, order,
deposit, atau signup berbayar. Data: OKX public REST + CoinGecko (tanpa key).

Cara pakai:
  python3 advisor.py                     # scan watchlist, rekomendasi saja
  python3 advisor.py --paper             # + update paper ledger + paper log
  python3 advisor.py --symbol BTC        # analisis satu simbol (dua arah)
  python3 advisor.py --account-usd 1000 --risk-pct 0.25
  python3 advisor.py --min-confluence 4  # gate konfluensi lebih ketat
  python3 advisor.py --engine mk         # mesin sinyal (default mk interim)

Output (workdir trade-advisor/):
  reports/advisor-YYYY-MM-DD-HHMM.md  laporan lengkap per run
  signals-YYYY-MM-DD.md               sinyal hari ini (format mk-method)
  signals_state.json                  dedup (4 jam, seperti mk-method)
  runs/YYYYMMDD-HHMM.json             rekaman run (checked + rekomendasi)
  paper_ledger.json / paper-log-*.md  hanya dengan --paper
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "mk-method"))
import mk_method_scan as M  # noqa: E402 — reuse: universe, screening, OKX fetch
import analysis as A  # noqa: E402
import confluence as C  # noqa: E402
import context as CX  # noqa: E402
import engine as ENG  # noqa: E402
import sizing as SZ  # noqa: E402

WORKDIR = os.path.dirname(os.path.abspath(__file__))
REPORTS = os.path.join(WORKDIR, "reports")
RUNS = os.path.join(WORKDIR, "runs")
WIB = timezone(timedelta(hours=7))

DEDUP_HOURS = 4
FILL_WINDOW_HOURS = 1
POSITION_MAX_HOURS = 48
DEFAULT_ACCOUNT_USD = 10000.0
DEFAULT_RISK_PCT = 0.25  # % akun per trade (panduan backtest MK: max DD ~96R)


def wib_now():
    return datetime.now(WIB)


def fetch_candles_bar(inst_id, bar, limit=100):
    """OKX candles for any bar (15m/1H/4H), chronological, with confirm flag."""
    data = M.http_get(M.OKX_CANDLES_URL,
                      params={"instId": inst_id, "bar": bar, "limit": str(limit)})
    out = []
    for row in reversed(data.get("data", [])):
        out.append({"ts": int(row[0]), "o": float(row[1]), "h": float(row[2]),
                    "l": float(row[3]), "c": float(row[4]), "v": float(row[5]),
                    "confirm": row[8]})
    return out


def last_closed_index(candles):
    return M.last_closed_index(candles)


# ---------------------------------------------------------------- paper ledger
# Same schema + semantics as mk-method/paper_ledger.json (pending fill 1h,
# TP1 2R / SL / timeout 48h), but stored in THIS workdir — the running
# forward-test ledgers are never touched.
def load_ledger():
    p = os.path.join(WORKDIR, "paper_ledger.json")
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return {"created": wib_now().isoformat(), "positions": []}


def save_ledger(led):
    with open(os.path.join(WORKDIR, "paper_ledger.json"), "w") as f:
        json.dump(led, f, indent=1)


def paper_update(recs, events):
    led = load_ledger()
    now_ms = int(time.time() * 1000)
    now = wib_now()
    for s in recs:
        pid = "%s-%s-%d" % (s["symbol"], s["direction"], s["signal_ts"])
        if any(p["id"] == pid for p in led["positions"]):
            continue
        led["positions"].append({
            "id": pid, "symbol": s["symbol"], "instId": s["instId"],
            "direction": s["direction"], "entry": s["entry"], "sl": s["sl"],
            "tp1": s["tp1"], "tp2": s["tp2"], "risk": s["risk"],
            "confluence": s["confluence"],
            "status": "pending_fill", "signal_ts": s["signal_ts"],
            "signal_time_wib": s["signal_time_wib"],
            "fill_ts": None, "close_ts": None, "close_price": None,
            "outcome_R": None, "close_reason": None,
        })
        events.append("PAPER OPEN (pending fill): %s %s entry %.6g SL %.6g TP1 %.6g "
                      "(konfluensi %d/5, sinyal %s WIB)"
                      % (s["symbol"], s["direction"].upper(), s["entry"], s["sl"],
                         s["tp1"], s["confluence"], s["signal_time_wib"]))
    for p in led["positions"]:
        if p["status"] in ("closed", "expired"):
            continue
        candles = M.fetch_candles(p["instId"], limit=200)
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
                p["fill_time_wib"] = datetime.fromtimestamp(
                    filled["ts"] / 1000, WIB).strftime("%Y-%m-%d %H:%M")
                events.append("PAPER FILLED: %s %s @ %.6g (%s WIB)"
                              % (p["symbol"], p["direction"].upper(), p["entry"],
                                 p["fill_time_wib"]))
            elif now_ms - p["signal_ts"] > FILL_WINDOW_HOURS * 3600 * 1000:
                p["status"] = "expired"
                events.append("PAPER EXPIRED (no fill in %dh): %s %s entry %.6g"
                              % (FILL_WINDOW_HOURS, p["symbol"],
                                 p["direction"].upper(), p["entry"]))
        if p["status"] == "open":
            closed = None
            for c in candles:
                if c["ts"] <= p["fill_ts"]:
                    continue
                if p["direction"] == "long":
                    sl_hit = c["l"] <= p["sl"]
                    tp_hit = c["h"] >= p["tp1"]
                else:
                    sl_hit = c["h"] >= p["sl"]
                    tp_hit = c["l"] <= p["tp1"]
                if sl_hit and tp_hit:
                    closed = (c, "sl")
                    break
                if sl_hit:
                    closed = (c, "sl")
                    break
                if tp_hit:
                    closed = (c, "tp1")
                    break
            if closed:
                c, reason = closed
                p["status"] = "closed"
                p["close_ts"] = c["ts"]
                p["close_time_wib"] = datetime.fromtimestamp(
                    c["ts"] / 1000, WIB).strftime("%Y-%m-%d %H:%M")
                p["close_price"] = p["sl"] if reason == "sl" else p["tp1"]
                p["outcome_R"] = -1.0 if reason == "sl" else 2.0
                p["close_reason"] = reason
                events.append("PAPER CLOSED (%s): %s %s @ %.6g outcome %+.2fR (%s WIB)"
                              % (reason.upper(), p["symbol"], p["direction"].upper(),
                                 p["close_price"], p["outcome_R"], p["close_time_wib"]))
            elif now_ms - p["fill_ts"] > POSITION_MAX_HOURS * 3600 * 1000:
                last = candles[-1]
                p["status"] = "closed"
                p["close_ts"] = last["ts"]
                p["close_time_wib"] = datetime.fromtimestamp(
                    last["ts"] / 1000, WIB).strftime("%Y-%m-%d %H:%M")
                p["close_price"] = last["c"]
                signed = ((last["c"] - p["entry"]) / p["risk"]
                          if p["direction"] == "long"
                          else (p["entry"] - last["c"]) / p["risk"])
                p["outcome_R"] = round(signed, 4)
                p["close_reason"] = "timeout_48h"
                events.append("PAPER CLOSED (timeout 48h): %s %s @ %.6g outcome %+.2fR (%s WIB)"
                              % (p["symbol"], p["direction"].upper(), p["close_price"],
                                 p["outcome_R"], p["close_time_wib"]))
    save_ledger(led)
    return led


def load_state():
    p = os.path.join(WORKDIR, "signals_state.json")
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return {}


def save_state(state):
    with open(os.path.join(WORKDIR, "signals_state.json"), "w") as f:
        json.dump(state, f, indent=1)


# ---------------------------------------------------------------- analyze one symbol
def analyze_symbol(inst_id, symbol, side, engine_mod, args):
    """Run the full pipeline for one symbol+direction.

    Returns (recommendation dict | None, checked record dict).
    """
    c15 = fetch_candles_bar(inst_id, "15m", limit=300)
    c1h = fetch_candles_bar(inst_id, "1H", limit=120)
    c4h = fetch_candles_bar(inst_id, "4H", limit=120)
    idx = last_closed_index(c15)
    base = {"instId": inst_id, "symbol": symbol, "side": side,
            "signal_ts": c15[idx]["ts"],
            "signal_time_wib": datetime.fromtimestamp(
                c15[idx]["ts"] / 1000, WIB).strftime("%Y-%m-%d %H:%M")}
    if idx < 200:
        return None, {**base, "verdict": "NO_TRADE",
                      "reason": "data kurang (15M < 200 candle)"}
    pre = CX.precompute(c15, c1h, c4h)
    res = CX.analyze(c15, idx, side, pre, engine_mod, min_conf=args.min_confluence)
    ctx = res["ctx"]
    checked = {**base, "verdict": res["verdict"], "reason": res["reason"] or ""}
    if res["signal"] is not None:
        checked["confluence"] = res["confluence"]["score"]
        checked["components"] = res["confluence"]["components"]
    if res["verdict"] != "RECOMMEND":
        if res["gates"] is not None:
            checked["gate_reasons"] = res["gates"]["reasons"]
        return None, checked
    sig = res["signal"]
    size = SZ.position_size(args.account_usd, args.risk_pct,
                            sig["entry"], sig["sl"])
    ema21 = ctx["ema21"][idx]
    if side == "long":
        invalidation = ("close 15M di bawah SL %.6g atau di bawah EMA21 %.6g"
                        % (sig["sl"], ema21))
    else:
        invalidation = ("close 15M di atas SL %.6g atau di atas EMA21 %.6g"
                        % (sig["sl"], ema21))
    rec = {
        **base, "direction": side,
        "entry": sig["entry"], "sl": sig["sl"], "tp1": sig["tp1"],
        "tp2": sig["tp2"], "tp2_source": sig["metrics"].get("tp2_source", "3R"),
        "risk": sig["risk"], "risk_pct": sig["risk_pct"],
        "engine": sig["engine"],
        "confluence": res["confluence"]["score"],
        "components": res["confluence"]["components"],
        "confluence_details": res["confluence"]["details"],
        "htf1h": ctx["htf1h"], "htf4h": ctx["htf4h"],
        "regime": ctx["regime"], "structure": ctx["structure"],
        "bear_case": res["bear_case"],
        "invalidation": invalidation,
        "sizing": size,
        "rsi14": ctx["rsi14"][idx],
        "atr14": ctx["atr14"][idx],
    }
    return rec, {**checked, "recommendation": True}


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="Brio Trade Advisor (MVP) — rekomendasi entry+exit, paper only")
    ap.add_argument("--paper", action="store_true", help="update paper ledger + paper log")
    ap.add_argument("--symbol", type=str, default=None, help="analisis satu simbol saja (mis. BTC)")
    ap.add_argument("--top", type=int, default=15, help="top gainers/losers dicek (default 15)")
    ap.add_argument("--account-usd", type=float, default=DEFAULT_ACCOUNT_USD)
    ap.add_argument("--risk-pct", type=float, default=DEFAULT_RISK_PCT,
                    help="%% akun per trade, maks 1.0 (default 0.25)")
    ap.add_argument("--min-confluence", type=int, default=C.MIN_CONF,
                    help="gate konfluensi minimum /5 (default 3)")
    ap.add_argument("--engine", type=str, default="mk",
                    help="mesin sinyal: mk (interim) | own-method (bila sudah terdaftar)")
    args = ap.parse_args()

    now = wib_now()
    run_id = now.strftime("%Y%m%d-%H%M")
    engine_mod = ENG.load_engine(args.engine)
    print("[advisor] %s WIB — engine: %s, min konfluensi %d/5, akun $%.2f, risiko %.2f%%/trade"
          % (now.strftime("%Y-%m-%d %H:%M"), args.engine, args.min_confluence,
             args.account_usd, args.risk_pct))

    if args.symbol:
        sym = args.symbol.upper()
        inst_id = "%s-USDT-SWAP" % sym
        targets = [(inst_id, sym, d) for d in ("long", "short")]
        watch_n, mapping_n = 1, 1
    else:
        coins, uni_src = M.load_universe()
        bases = M.okx_usdt_swap_bases()
        mapping = M.map_universe_to_okx(coins, bases)
        watch = M.screen_watchlist(mapping, args.top)
        targets = [(inst_id, row["symbol"], row["side"])
                   for inst_id, row in sorted(watch.items())]
        watch_n, mapping_n = len(watch), len(mapping)
        print("[advisor] universe top200 CoinGecko (%s): %d perps OKX, watchlist %d"
              % (uni_src, mapping_n, watch_n))

    state = load_state()
    now_ms = int(time.time() * 1000)
    recs, checked = [], []
    for inst_id, symbol, side in targets:
        try:
            rec, chk = analyze_symbol(inst_id, symbol, side, engine_mod, args)
        except Exception as e:  # noqa: BLE001
            print("[advisor] WARN %s: %s" % (inst_id, e))
            checked.append({"instId": inst_id, "symbol": symbol, "side": side,
                            "verdict": "ERROR", "reason": str(e)})
            continue
        checked.append(chk)
        if rec is None:
            continue
        key = "%s:%s" % (rec["symbol"], rec["direction"])
        if now_ms - state.get(key, 0) < DEDUP_HOURS * 3600 * 1000:
            print("[advisor] dedup skip %s (rekomendasi <4 jam lalu)" % key)
            continue
        state[key] = now_ms
        recs.append(rec)
    save_state(state)

    run = {"run_id": run_id, "time_wib": now.isoformat(),
           "engine": args.engine, "min_confluence": args.min_confluence,
           "account_usd": args.account_usd, "risk_pct": args.risk_pct,
           "watchlist_n": watch_n, "checked": checked,
           "recommendations": recs}
    with open(os.path.join(RUNS, "%s.json" % run_id), "w") as f:
        json.dump(run, f, indent=1)

    # ---- markdown report per run
    lines = ["# Brio Trade Advisor — %s WIB" % now.strftime("%Y-%m-%d %H:%M"),
             "",
             "Engine: **%s** (interim MK-method — lihat README untuk swap ke own-method v1). "
             "Gate: konfluensi >= %d/5, bias 1H+4H EMA50 searah, R:R >= 1,5. "
             "Akun $%.2f, risiko %.2f%%/trade. Dicek: %d simbol."
             % (args.engine, args.min_confluence, args.account_usd,
                args.risk_pct, len(checked)),
             "",
             "REKOMENDASI SAJA — bukan order, bukan live trading.",
             ""]
    if recs:
        for r in recs:
            lines += [
                "## %s — %s (konfluensi %d/5)" % (r["symbol"], r["direction"].upper(), r["confluence"]),
                "- Entry (limit): **%.6g** | SL: **%.6g** | TP1 (2R): **%.6g** | TP2 (%s): **%.6g**"
                % (r["entry"], r["sl"], r["tp1"], r["tp2_source"], r["tp2"]),
                "- Risiko: %.6g (%.2f%% dari entry) | R:R TP1 = %.2f" % (r["risk"], r["risk_pct"], abs(r["tp1"] - r["entry"]) / r["risk"]),
                "- Konfluensi: " + ", ".join("%s=%d" % kv for kv in r["components"].items()),
                "  - tren: %s" % r["confluence_details"]["tren"],
                "  - level: %s" % r["confluence_details"]["level"],
                "  - candle: %s" % r["confluence_details"]["candle"],
                "  - momentum: %s" % r["confluence_details"]["momentum"],
                "  - volume: %s" % r["confluence_details"]["volume"],
                "- HTF: 1H close %.6g vs EMA50 %.6g (%+.2f%%); 4H close %.6g vs EMA50 %.6g (%+.2f%%)"
                % (r["htf1h"]["close"], r["htf1h"]["ema50"], r["htf1h"]["dist_pct"],
                   r["htf4h"]["close"], r["htf4h"]["ema50"], r["htf4h"]["dist_pct"]),
                "- Struktur: rezim %s; %s" % (r["regime"], r["structure"]),
                "- Sizing (akun $%.2f, risiko %.2f%%): risiko $%.2f -> %.6g %s (notional $%.2f)"
                % (args.account_usd, args.risk_pct, r["sizing"]["risk_usd"],
                   r["sizing"]["qty"], r["symbol"], r["sizing"]["notional_usd"]),
                "- Invalidation: %s" % r["invalidation"],
            ]
            if r["bear_case"]:
                lines.append("- Bear case:")
                lines += ["  - %s" % b for b in r["bear_case"]]
            lines += ["- Sinyal: close 15M %s WIB; RSI(14) %.1f; ATR(14) %.6g"
                      % (r["signal_time_wib"], r["rsi14"], r["atr14"]), ""]
    else:
        lines.append("Tidak ada rekomendasi pada run ini (semua simbol NO_TRADE).")
        lines.append("")
    lines.append("## Dicek (%d simbol)" % len(checked))
    for ch in checked:
        extra = ""
        if ch.get("confluence") is not None:
            extra = " konfluensi %d/5" % ch["confluence"]
        if ch.get("gate_reasons"):
            extra += " | " + "; ".join(ch["gate_reasons"])
        reason_txt = (" — " + ch["reason"]) if ch.get("reason") else ""
        lines.append("- %s %s: %s%s%s" % (ch["symbol"], ch["side"], ch["verdict"],
                                          reason_txt, extra))
    with open(os.path.join(REPORTS, "advisor-%s.md" % run_id), "w") as f:
        f.write("\n".join(lines) + "\n")

    with open(os.path.join(WORKDIR, "signals-%s.md" % now.strftime("%Y-%m-%d")), "a") as f:
        f.write("\n".join(lines) + "\n")

    events = []
    if args.paper:
        led = paper_update(recs, events)
        st = M.paper_stats(led)
        with open(os.path.join(WORKDIR, "paper-log-%s.md" % now.strftime("%Y-%m-%d")), "a") as f:
            f.write("\n## Run %s WIB\n" % now.strftime("%H:%M"))
            for e in events:
                f.write("- %s\n" % e)
            if not events:
                f.write("- Tidak ada event paper baru.\n")
            f.write("- Stats: total %d posisi | open %d | pending %d | closed %d | "
                    "win rate %s%% | total %sR | avg %sR\n"
                    % (st["total_positions"], st["open"], st["pending"], st["closed"],
                       st["win_rate"] if st["win_rate"] is not None else "-",
                       st["total_R"], st["avg_R"]))
        print("[advisor] PAPER stats: %s" % st)

    print("[advisor] DONE: %d rekomendasi dari %d simbol dicek" % (len(recs), len(checked)))
    for r in recs:
        print("  RECOMMEND %s %s entry %.6g SL %.6g TP1 %.6g TP2 %.6g "
              "(konfluensi %d/5, risk %.2f%%)"
              % (r["symbol"], r["direction"].upper(), r["entry"], r["sl"],
                 r["tp1"], r["tp2"], r["confluence"], r["risk_pct"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
