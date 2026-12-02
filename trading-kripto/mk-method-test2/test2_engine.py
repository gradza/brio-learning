#!/usr/bin/env python3
"""Test #2 MK — shared signal engine (7 varian, 2 entry TF).

Desain: ~/workspace/brio-belajar/trading-kripto/mk-method-mtf/KAJIAN-TEST-BARU.md
§1.1 (definisi tegas), §6 (jadwal), §7 (risk 0,5% + cap 10), §8 (buffer 0,25%),
§9 (perbandingan pra-daftar) + Addendum 27 Nov 09:12 (EMA34/EMA100 DITOLAK —
tetap EMA21 entry, EMA50 filter).

Aturan (FIXED sejak awal test — jangan ubah di tengah test):
- Universe: top-200-USDT FIXED list (snapshot universe_test2_20261127.json),
  volume USDT = volCcyQuote24h bila ada else volCcy24h x last. TANPA floor $5M.
- Screening: top-15 gainers (long) / bottom-15 losers (short) harian DI DALAM
  top-200, dari OKX /market/tickers.
- Entry (mk_rules, sama di semua varian, hanya TF beda): close di atas/di bawah
  EMA 21 TF entry; body >= 60% range; wick sisi trade <= 20%; volume >= 1,5x
  candle sebelumnya; avoid-filter ON (range > 2x ATR(14) ATAU harga > 3% dari
  EMA 21 -> tolak). Entry limit di close candle sinyal.
- SL baseline: LONG = max(low candle entry, EMA21); SHORT = min(high candle
  entry, EMA21). R = |entry - SL|.
- SL ber-buffer (semua varian KECUALI T2-1): LONG SL = baseline x (1 - 0,25%);
  SHORT SL = baseline x (1 + 0,25%). TP = entry +/- 2R dari SL BARU (TP menjauh).
- Fill expiry: grup 15M = 1 jam; grup 1H = 4 jam (4 candle). Timeout 48 jam.
- Risk 0,5%/trade; cap max-open 10 posisi per varian (heat maks 5%).
  Cap dicek SEBELUM fill; posisi yang dihitung = open + pending_fill
  (komitmen yang akan jadi open bila ter-fill — konservatif untuk heat).
  Sinyal terblokir cap dicatat blocked alasan max-open, TIDAK diantre,
  TIDAK masuk ledger sebagai pending; kedaluwarsa mengikuti fill expiry.
- Satu posisi terbuka per simbol per varian. Dedup sinyal 4 jam per
  (varian, simbol, arah) — hanya diperbarui bila posisi benar ditambahkan.
- Scanner memeriksa SETIAP candle yang sudah close sejak run terakhir
  (pelajaran test #1: run per jam yang hanya memeriksa candle terakhir =
  sampling 25%). Run pertama hanya memeriksa candle terakhir yang close
  (tanpa backfill histori).
- Fill/TP/SL/timeout dicek pada candle 15M (granularitas paling halus),
  untuk kedua grup (§6.1: cron 1-jam memeriksa semua candle 15M sejak fill).
- Pelajaran test #1 / own-method yang DIPATUHI di sini:
  bar OKX HARUS "15m"/"1H"/"4H"/"1D" (lowercase "1d"/"4h"/"1h" DITOLAK
  code 51000, data kosong); fetch_candles HARUS raise bila code OKX != "0";
  universe diurutkan volume USDT.

Paper trading only — TIDAK ADA real trading, TIDAK ADA API key, TIDAK ADA order.
"""
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "mk-method"))
import mk_rules as R

WORKDIR = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(WORKDIR, "data")
RUNS = os.path.join(WORKDIR, "runs")
UNIVERSE_PATH = os.path.expanduser(
    "~/workspace/brio-belajar/trading-kripto/mk-method-mtf/universe_test2_20261127.json")
WIB = timezone(timedelta(hours=7))

OKX_TICK_URL = "https://www.okx.com/api/v5/market/tickers?instType=SWAP"
OKX_CANDLES_URL = "https://www.okx.com/api/v5/market/candles"

RISK_PCT = 0.005          # 0,5% per trade
CAP_MAX_OPEN = 10         # per varian
BUFFER_PCT = 0.0025       # 0,25% SL buffer
DEDUP_HOURS = 4
POSITION_MAX_HOURS = 48
TOP_N = 15
MTF_PERIOD = 50
EQUITY_START = 100.0

# variant_id -> (group, entry_bar, filters, buffered, fill_window_h)
# filters: list of (bar, period, reason) in evaluation order
VARIANTS = {
    "T2-1":  {"group": "15M", "entry_bar": "15m", "filters": [],
              "buffered": False, "fill_h": 1},
    "T2-1b": {"group": "15M", "entry_bar": "15m", "filters": [],
              "buffered": True, "fill_h": 1},
    "T2-2a": {"group": "15M", "entry_bar": "15m",
              "filters": [("1H", MTF_PERIOD, "mtf-1h")],
              "buffered": True, "fill_h": 1},
    # REVISI DESAIN 27 Nov 2026 ~22:54 WIB (keputusan Melatix): T2-2a semula
    # filter 4H saja -> jadi filter 1H saja, pola [1H, 1H+4H] seperti grup 1H
    # [4H, 4H+1D]. Alasan: 4H dominan sehingga [4H, 1H+4H] terlalu mirip.
    # Data v1 (filter 4H, 27 Nov 09:31-22:56 WIB, 20 closed -2.0R) diarsipkan
    # di ledger_T2-2a_v1_4H_20261127.json + method Space 14 diarsipkan;
    # ledger T2-2a direset dan method Space baru didaftarkan. T2-2b tetap
    # [1H, 4H]. Perbandingan §9 berubah: 2a vs 1b = efek filter 1H;
    # 2b vs 2a = efek penambahan 4H di atas 1H.
    "T2-2b": {"group": "15M", "entry_bar": "15m",
              "filters": [("1H", MTF_PERIOD, "mtf-1h"),
                          ("4H", MTF_PERIOD, "mtf-4h")],
              "buffered": True, "fill_h": 1},
    "T2-3":  {"group": "1H", "entry_bar": "1H", "filters": [],
              "buffered": True, "fill_h": 4},
    "T2-4a": {"group": "1H", "entry_bar": "1H",
              "filters": [("4H", MTF_PERIOD, "mtf-4h")],
              "buffered": True, "fill_h": 4},
    "T2-4b": {"group": "1H", "entry_bar": "1H",
              "filters": [("4H", MTF_PERIOD, "mtf-4h"),
                          ("1D", MTF_PERIOD, "mtf-1d")],
              "buffered": True, "fill_h": 4},
}


def wib_now():
    return datetime.now(WIB)


def ts_to_wib(ts_ms):
    return datetime.fromtimestamp(ts_ms / 1000, WIB).strftime("%Y-%m-%d %H:%M")


def iso_utc(ts_ms):
    return datetime.fromtimestamp(ts_ms / 1000, timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ")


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
    with open(UNIVERSE_PATH) as f:
        snap = json.load(f)
    return snap


def screen_watchlist(universe_symbols):
    """Top-15 gainers (long) / bottom-15 losers (short) di dalam top-200.
    Returns {instId: {symbol, instId, side, chg_pct, last, vol_usdt_24h}}."""
    data = http_get(OKX_TICK_URL)
    if data.get("code") != "0":
        raise RuntimeError(f"OKX tickers error code={data.get('code')} "
                           f"msg={data.get('msg')}")
    tickers = {t["instId"]: t for t in data.get("data", [])}
    rows = []
    for sym in universe_symbols:
        inst_id = f"{sym}-USDT-SWAP"
        t = tickers.get(inst_id)
        if not t:
            continue
        try:
            last = float(t["last"])
            open24 = float(t["open24h"])
            qv = t.get("volCcyQuote24h")
            vol = float(qv) if qv is not None else float(t["volCcy24h"]) * last
        except (KeyError, ValueError, TypeError):
            continue
        if open24 <= 0:
            continue
        rows.append({"symbol": sym, "instId": inst_id, "last": last,
                     "chg_pct": (last - open24) / open24 * 100.0,
                     "vol_usdt_24h": vol})
    gainers = sorted(rows, key=lambda r: r["chg_pct"], reverse=True)[:TOP_N]
    losers = sorted(rows, key=lambda r: r["chg_pct"])[:TOP_N]
    watch = {}
    for r in gainers:
        watch[r["instId"]] = {**r, "side": "long"}
    for r in losers:
        watch[r["instId"]] = {**r, "side": "short"}
    return watch


# ---------------------------------------------------------------- candles
def fetch_candles(inst_id, bar, limit=100):
    """OKX candles, chronological, closed candles only.
    HARUS raise bila code OKX != '0' (pelajaran own-method 26 Nov)."""
    data = http_get(OKX_CANDLES_URL, params={"instId": inst_id, "bar": bar,
                                             "limit": str(limit)})
    if data.get("code") != "0":
        raise RuntimeError(
            f"OKX candles error code={data.get('code')} "
            f"msg={data.get('msg')} bar={bar} inst={inst_id}")
    out = []
    for row in reversed(data.get("data", [])):  # API returns newest first
        if row[8] != "1":
            continue  # only fully-closed candles
        out.append({"ts": int(row[0]), "o": float(row[1]), "h": float(row[2]),
                    "l": float(row[3]), "c": float(row[4]), "v": float(row[5]),
                    "confirm": row[8]})
    out.sort(key=lambda c: c["ts"])
    return out


# ---------------------------------------------------------------- filters
def mtf_filter_ok(inst_id, direction, filters):
    """Per filter (bar, period, reason): last closed candle close vs EMA(period).
    Returns (ok, info, blocked_reason_or_None). Fetches per bar once here;
    caller caches across variants via the `cache` dict on the signal dict.
    MTF state dipakai apa adanya pada saat scan (run tiap 15 mnt / 1 jam)."""
    info = {}
    for bar, period, reason in filters:
        candles = fetch_candles(inst_id, bar=bar, limit=100)
        if len(candles) < period:
            return False, info, {"reason": f"{reason}-not-enough-history",
                                 "n": len(candles)}
        closes = [c["c"] for c in candles]
        e = R.ema(closes, period)
        last_c, last_e = candles[-1]["c"], e[-1]
        if last_e is None:
            return False, info, {"reason": f"{reason}-no-ema", "n": len(candles)}
        ok = last_c > last_e if direction == "long" else last_c < last_e
        info[bar] = {"close": last_c, "ema": last_e,
                     "ts": candles[-1]["ts"],
                     "time_wib": ts_to_wib(candles[-1]["ts"]),
                     "dist_pct": round((last_c - last_e) / last_e * 100, 3)}
        if not ok:
            return False, info, {"reason": reason, "bar": bar, "info": info}
    return True, info, None


def evaluate_entry(candles, idx, direction):
    """Entry rules mk_rules pada candle idx. Returns (levels or None, failed)."""
    if idx < max(R.EMA_PERIOD, R.ATR_PERIOD, R.VOL_AVG_WINDOW):
        return None, ["not_enough_history"]
    closes = [c["c"] for c in candles[:idx + 1]]
    ema21 = R.ema(closes)
    atr14 = R.atr(candles[:idx + 1])
    ev = R.evaluate(candles[:idx + 1], idx, direction, ema21, atr14,
                    vol_mode="mult", avoid_on=True)
    if not ev["passed"]:
        return None, ev["failed"]
    lv = R.compute_levels(candles[:idx + 1], idx, direction, ema21)
    if lv["risk"] <= 0:
        return None, ["zero_risk"]
    return {"entry": lv["entry"], "sl_base": lv["sl"], "risk_base": lv["risk"],
            "risk_pct_base": lv["risk_pct"], "ema21": ema21[idx],
            "body_frac": ev["metrics"]["body_frac"],
            "wick_frac": ev["metrics"]["wick_frac"],
            "vol_ratio_prev": ev["metrics"].get("vol_ratio_prev"),
            "engulfing": ev["metrics"]["engulfing"],
            "range_atr_ratio": ev["metrics"].get("range_atr_ratio"),
            "ext_pct": ev["metrics"].get("ext_pct")}, []


def apply_buffer(levels, direction, buffered):
    """SL + TP final per varian. T2-1: baseline apa adanya.
    Ber-buffer: SL = baseline x (1 -/+ 0,25%); R baru; TP = entry +/- 2R baru."""
    entry = levels["entry"]
    if not buffered:
        sl, r = levels["sl_base"], levels["risk_base"]
    elif direction == "long":
        sl = levels["sl_base"] * (1 - BUFFER_PCT)
        r = entry - sl
    else:
        sl = levels["sl_base"] * (1 + BUFFER_PCT)
        r = sl - entry
    if r <= 0:
        return None
    tp = entry + 2 * r if direction == "long" else entry - 2 * r
    return {"entry": entry, "sl": sl, "tp": tp, "risk": r,
            "risk_pct": r / entry * 100 if entry else 0.0,
            "sl_base": levels["sl_base"]}


# ---------------------------------------------------------------- ledgers
def ledger_path(variant):
    return os.path.join(WORKDIR, f"ledger_{variant}.json")


def load_ledger(variant):
    p = ledger_path(variant)
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    cfg = VARIANTS[variant]
    return {"variant": variant, "group": cfg["group"],
            "entry_bar": cfg["entry_bar"], "buffered": cfg["buffered"],
            "filters": [f[2] for f in cfg["filters"]],
            "fill_window_h": cfg["fill_h"],
            "risk_pct_per_trade": RISK_PCT, "cap_max_open": CAP_MAX_OPEN,
            "created": wib_now().isoformat(), "positions": [], "blocked": [],
            "equity": {"start": EQUITY_START, "current": EQUITY_START,
                       "peak": EQUITY_START, "mdd_pct": 0.0},
            "mdd_R_chrono": 0.0}


def save_ledger(variant, led):
    with open(ledger_path(variant), "w") as f:
        json.dump(led, f, indent=1)


def open_count(led):
    return len([p for p in led["positions"]
                if p["status"] in ("open", "pending_fill")])


def update_equity(led, outcome_R):
    """Equity hipotetis: equity *= (1 + outcome_R x 0,5%), berurutan close."""
    eq = led["equity"]
    eq["current"] = round(eq["current"] * (1 + outcome_R * RISK_PCT), 4)
    eq["peak"] = max(eq["peak"], eq["current"])
    if eq["peak"] > 0:
        eq["mdd_pct"] = round((eq["peak"] - eq["current"]) / eq["peak"] * 100, 2)
    # MDD_R kronologis: kurva R kumulatif berurutan close
    closed = sorted([p for p in led["positions"] if p["status"] == "closed"
                     and p.get("close_ts")],
                    key=lambda p: p["close_ts"])
    cum, peak, mdd = 0.0, 0.0, 0.0
    for p in closed:
        cum += p.get("outcome_R") or 0
        peak = max(peak, cum)
        mdd = max(mdd, peak - cum)
    led["mdd_R_chrono"] = round(mdd, 2)


def ledger_update(variant, events):
    """Fill/close monitoring semua posisi non-closed varian, candle 15M.
    Returns ledger. Dipanggil tiap run (kedua grup)."""
    led = load_ledger(variant)
    cfg = VARIANTS[variant]
    now_ms = int(time.time() * 1000)
    changed = False
    for p in led["positions"]:
        if p["status"] in ("closed", "expired"):
            continue
        try:
            candles = fetch_candles(p["instId"], bar="15m", limit=200)
        except Exception as e:  # noqa: BLE001
            events.append(f"[{variant}] WARN {p['symbol']}: gagal ambil candle "
                          f"15M untuk monitoring: {e}")
            continue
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
                p["fill_time_wib"] = ts_to_wib(filled["ts"])
                changed = True
                events.append(f"[{variant}] PAPER FILLED: {p['symbol']} "
                              f"{p['direction'].upper()} @ {p['entry']:.6g} "
                              f"({p['fill_time_wib']} WIB)")
            elif now_ms - p["signal_ts"] > cfg["fill_h"] * 3600 * 1000:
                p["status"] = "expired"
                changed = True
                events.append(f"[{variant}] PAPER EXPIRED (no fill in "
                              f"{cfg['fill_h']}h): {p['symbol']} "
                              f"{p['direction'].upper()} entry {p['entry']:.6g}")
        if p["status"] == "open":
            closed = None
            for c in candles:
                if c["ts"] <= p["fill_ts"]:
                    continue
                if p["direction"] == "long":
                    sl_hit = c["l"] <= p["sl"]
                    tp_hit = c["h"] >= p["tp"]
                else:
                    sl_hit = c["h"] >= p["sl"]
                    tp_hit = c["l"] <= p["tp"]
                if sl_hit and tp_hit:
                    closed = (c, "sl")  # konservatif: SL menang satu candle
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
                p["close_time_wib"] = ts_to_wib(c["ts"])
                p["close_price"] = p["sl"] if reason == "sl" else p["tp"]
                p["outcome_R"] = -1.0 if reason == "sl" else 2.0
                p["close_reason"] = reason
                update_equity(led, p["outcome_R"])
                p["equity_after"] = led["equity"]["current"]
                changed = True
                events.append(f"[{variant}] PAPER CLOSED ({reason.upper()}): "
                              f"{p['symbol']} {p['direction'].upper()} "
                              f"@ {p['close_price']:.6g} outcome "
                              f"{p['outcome_R']:+.2f}R ({p['close_time_wib']} WIB)")
            elif now_ms - p["fill_ts"] > POSITION_MAX_HOURS * 3600 * 1000:
                last = candles[-1]
                p["status"] = "closed"
                p["close_ts"] = last["ts"]
                p["close_time_wib"] = ts_to_wib(last["ts"])
                p["close_price"] = last["c"]
                signed = ((last["c"] - p["entry"]) / p["risk"]
                          if p["direction"] == "long"
                          else (p["entry"] - last["c"]) / p["risk"])
                p["outcome_R"] = round(signed, 4)
                p["close_reason"] = "timeout_48h"
                update_equity(led, p["outcome_R"])
                p["equity_after"] = led["equity"]["current"]
                changed = True
                events.append(f"[{variant}] PAPER CLOSED (timeout 48h): "
                              f"{p['symbol']} {p['direction'].upper()} "
                              f"@ {p['close_price']:.6g} outcome "
                              f"{p['outcome_R']:+.2f}R ({p['close_time_wib']} WIB)")
    if changed or not os.path.exists(ledger_path(variant)):
        save_ledger(variant, led)
    return led


def paper_stats(led):
    closed = [p for p in led["positions"] if p["status"] == "closed"]
    wins = [p for p in closed if (p.get("outcome_R") or 0) > 0]
    total_r = sum(p.get("outcome_R") or 0 for p in closed)
    gross_win = sum(p["outcome_R"] for p in wins)
    gross_loss = sum(-p["outcome_R"] for p in closed if (p.get("outcome_R") or 0) < 0)
    return {
        "total_positions": len(led["positions"]),
        "open": len([p for p in led["positions"] if p["status"] == "open"]),
        "pending": len([p for p in led["positions"] if p["status"] == "pending_fill"]),
        "expired": len([p for p in led["positions"] if p["status"] == "expired"]),
        "closed": len(closed),
        "wins": len(wins),
        "win_rate": round(len(wins) / len(closed) * 100, 1) if closed else None,
        "total_R": round(total_r, 2),
        "avg_R": round(total_r / len(closed), 3) if closed else None,
        "profit_factor": round(gross_win / gross_loss, 3) if gross_loss > 0 else None,
        "mdd_R_chrono": led.get("mdd_R_chrono", 0.0),
        "equity_current": led["equity"]["current"],
        "equity_mdd_pct": led["equity"]["mdd_pct"],
        "blocked_n": len(led.get("blocked", [])),
        "blocked_maxopen_n": len([b for b in led.get("blocked", [])
                                  if b["reason"] == "max-open"]),
    }


# ---------------------------------------------------------------- state
def state_path(group):
    return os.path.join(WORKDIR, f"signals_state_{group}.json")


def load_state(group):
    p = state_path(group)
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return {"last_entry_candle_ts": None, "dedup": {}}


def save_state(group, state):
    with open(state_path(group), "w") as f:
        json.dump(state, f, indent=1)


# ---------------------------------------------------------------- main scan
def run_group(group, variant_ids, paper=True, top_n=TOP_N):
    """Satu run scan untuk satu grup entry TF. Returns run record dict."""
    now = wib_now()
    run_id = now.strftime("%Y%m%d-%H%M")
    entry_bar = VARIANTS[variant_ids[0]]["entry_bar"]
    log_prefix = f"[test2-{group}]"
    print(f"{log_prefix} {now.strftime('%Y-%m-%d %H:%M WIB')} — scan grup {group} "
          f"({', '.join(variant_ids)})")
    snap = load_universe()
    universe_symbols = [s["symbol"] for s in snap["symbols"]]
    watch = screen_watchlist(universe_symbols)
    print(f"{log_prefix} universe fixed top-200 (snapshot "
          f"{snap['snapshot_time_wib'][:16]} WIB): {len(universe_symbols)} simbol; "
          f"watchlist {len(watch)} (top {top_n} gainers + top {top_n} losers)")
    state = load_state(group)
    last_ts = state.get("last_entry_candle_ts")
    now_ms = int(time.time() * 1000)

    checked, signals, blocked, fetch_errors = [], [], [], []
    mtf_cache = {}  # instId -> {bar: info} not needed; filter eval per symbol once
    for inst_id, row in sorted(watch.items()):
        try:
            candles = fetch_candles(inst_id, bar=entry_bar,
                                    limit=200 if entry_bar == "15m" else 100)
        except Exception as e:  # noqa: BLE001
            fetch_errors.append({"instId": inst_id, "error": str(e)})
            print(f"{log_prefix} WARN {inst_id}: candles fetch failed: {e}")
            continue
        if not candles:
            continue
        # candle baru yang sudah close sejak run terakhir (run pertama: hanya
        # candle terakhir — tanpa backfill histori)
        if last_ts is None:
            new_idx = [len(candles) - 1]
        else:
            new_idx = [i for i, c in enumerate(candles) if c["ts"] > last_ts]
        if not new_idx:
            checked.append({"instId": inst_id, "symbol": row["symbol"],
                            "side": row["side"], "new_candles": 0})
            continue
        # filter MTF dihitung sekali per simbol bila ada candle yang lolos entry
        mtf_results = {}
        for idx in new_idx:
            sig_candle = candles[idx]
            levels, failed = evaluate_entry(candles, idx, row["side"])
            if levels is None:
                continue
            # evaluasi filter per varian (cache per simbol+arah+set filter)
            for vid in variant_ids:
                cfg = VARIANTS[vid]
                finfo, blocked_reason = None, None
                if cfg["filters"]:
                    fkey = (inst_id, row["side"],
                            tuple(f[2] for f in cfg["filters"]))
                    if fkey not in mtf_results:
                        mtf_results[fkey] = mtf_filter_ok(
                            inst_id, row["side"], cfg["filters"])
                    ok, finfo, blocked_reason = mtf_results[fkey]
                    if not ok:
                        reason = blocked_reason["reason"]
                        blocked.append(_blocked_record(
                            vid, row, sig_candle, levels, cfg, reason))
                        continue
                fin = apply_buffer(levels, row["side"], cfg["buffered"])
                if fin is None:
                    continue
                sig = {"variant": vid, "symbol": row["symbol"],
                       "instId": inst_id, "direction": row["side"],
                       "entry": fin["entry"], "sl": fin["sl"], "tp": fin["tp"],
                       "risk": fin["risk"], "risk_pct": fin["risk_pct"],
                       "sl_base": fin["sl_base"],
                       "signal_ts": sig_candle["ts"],
                       "signal_time_wib": ts_to_wib(sig_candle["ts"]),
                       "signal_time_utc": iso_utc(sig_candle["ts"]),
                       "ema21": levels["ema21"],
                       "body_frac": levels["body_frac"],
                       "wick_frac": levels["wick_frac"],
                       "vol_ratio_prev": levels["vol_ratio_prev"],
                       "engulfing": levels["engulfing"],
                       "chg_pct_24h": round(row["chg_pct"], 2),
                       "vol_usdt_24h": round(row["vol_usdt_24h"]),
                       "mtf": finfo}
                # dedup 4 jam per (varian, simbol, arah)
                dkey = f"{vid}:{sig['symbol']}:{sig['direction']}"
                last_sig = state["dedup"].get(dkey, 0)
                if now_ms - last_sig < DEDUP_HOURS * 3600 * 1000:
                    continue
                signals.append(sig)
        checked.append({"instId": inst_id, "symbol": row["symbol"],
                        "side": row["side"], "new_candles": len(new_idx),
                        "signal": any(s["instId"] == inst_id for s in signals)})

    # maju last processed entry candle ts ke candle terakhir yang close
    _advance_state(group, state, entry_bar, watch)
    save_state(group, state)

    events = []
    accepted = []
    if paper:
        for sig in signals:
            vid = sig["variant"]
            led = load_ledger(vid)
            pid = f"{vid}-{sig['symbol']}-{sig['direction']}-{sig['signal_ts']}"
            if any(p["id"] == pid for p in led["positions"]):
                continue
            # satu posisi terbuka per simbol per varian
            if any(p["symbol"] == sig["symbol"]
                   and p["status"] in ("open", "pending_fill")
                   for p in led["positions"]):
                led["blocked"].append(_blocked_record(
                    vid, {"symbol": sig["symbol"], "instId": sig["instId"],
                          "side": sig["direction"]},
                    {"ts": sig["signal_ts"]}, {"entry": sig["entry"],
                    "sl_base": sig["sl_base"],
                    "risk_base": sig["risk"]}, VARIANTS[vid],
                    "symbol-already-open"))
                save_ledger(vid, led)
                continue
            # cap max-open SEBELUM fill
            if open_count(led) >= CAP_MAX_OPEN:
                led["blocked"].append(_blocked_record(
                    vid, {"symbol": sig["symbol"], "instId": sig["instId"],
                          "side": sig["direction"]},
                    {"ts": sig["signal_ts"]}, {"entry": sig["entry"],
                    "sl_base": sig["sl_base"],
                    "risk_base": sig["risk"]}, VARIANTS[vid], "max-open"))
                save_ledger(vid, led)
                events.append(f"[{vid}] BLOCKED max-open (cap {CAP_MAX_OPEN}): "
                              f"{sig['symbol']} {sig['direction'].upper()} "
                              f"entry {sig['entry']:.6g}")
                continue
            led["positions"].append({
                "id": pid, "variant": vid, "symbol": sig["symbol"],
                "instId": sig["instId"], "direction": sig["direction"],
                "entry": sig["entry"], "sl": sig["sl"], "tp": sig["tp"],
                "risk": sig["risk"], "risk_pct": sig["risk_pct"],
                "status": "pending_fill", "signal_ts": sig["signal_ts"],
                "signal_time_wib": sig["signal_time_wib"],
                "fill_ts": None, "close_ts": None, "close_price": None,
                "outcome_R": None, "close_reason": None,
            })
            save_ledger(vid, led)
            state["dedup"][f"{vid}:{sig['symbol']}:{sig['direction']}"] = now_ms
            accepted.append(sig)
            events.append(f"[{vid}] PAPER OPEN (pending fill): {sig['symbol']} "
                          f"{sig['direction'].upper()} entry {sig['entry']:.6g} "
                          f"SL {sig['sl']:.6g} TP {sig['tp']:.6g} "
                          f"(signal {sig['signal_time_wib']} WIB)")
        save_state(group, state)
        # blocked MTF dicatat ke ledger masing-masing varian
        for b in blocked:
            led = load_ledger(b["variant"])
            if not any(x["symbol"] == b["symbol"]
                       and x["signal_ts"] == b["signal_ts"]
                       and x["reason"] == b["reason"]
                       for x in led["blocked"]):
                led["blocked"].append(b)
                save_ledger(b["variant"], led)
        # monitoring fill/close semua varian grup
        for vid in variant_ids:
            ledger_update(vid, events)

    run = {"run_id": f"{group}-{run_id}", "time_wib": now.isoformat(),
           "group": group, "variants": variant_ids, "entry_bar": entry_bar,
           "universe": "fixed top-200-USDT snapshot "
                       f"{snap['snapshot_time_wib'][:16]} WIB",
           "data_source": "OKX USDT-SWAP (public)",
           "watchlist_n": len(watch), "checked_n": len(checked),
           "fetch_errors": fetch_errors,
           "signals_n": len(signals), "accepted_n": len(accepted),
           "blocked_n": len(blocked),
           "checked": checked, "signals": signals, "blocked": blocked,
           "events": events}
    with open(os.path.join(RUNS, f"{group}-{run_id}.json"), "w") as f:
        json.dump(run, f, indent=1)

    _write_md_logs(group, variant_ids, now, watch, signals, blocked, events,
                   fetch_errors)
    print(f"{log_prefix} DONE: {len(accepted)} posisi baru / {len(signals)} "
          f"sinyal dari {len(checked)} simbol dicek; {len(blocked)} diblokir "
          f"(MTF/cap); {len(fetch_errors)} fetch error")
    return run


def _blocked_record(vid, row, sig_candle, levels, cfg, reason):
    fin = apply_buffer(levels, row["side"], cfg["buffered"])
    return {"variant": vid, "symbol": row["symbol"], "instId": row.get("instId"),
            "direction": row["side"], "signal_ts": sig_candle["ts"],
            "signal_time_wib": ts_to_wib(sig_candle["ts"]),
            "reason": reason,
            "entry": fin["entry"] if fin else levels.get("entry"),
            "sl": fin["sl"] if fin else None,
            "tp": fin["tp"] if fin else None,
            "blocked_at_wib": wib_now().strftime("%Y-%m-%d %H:%M")}


def _advance_state(group, state, entry_bar, watch):
    """Maju last_entry_candle_ts ke candle terakhir yang sudah close,
    diambil dari simbol watchlist pertama yang berhasil di-fetch."""
    for inst_id in sorted(watch):
        try:
            candles = fetch_candles(inst_id, bar=entry_bar, limit=2)
        except Exception:  # noqa: BLE001
            continue
        if candles:
            ts = candles[-1]["ts"]
            prev = state.get("last_entry_candle_ts")
            if prev is None or ts > prev:
                state["last_entry_candle_ts"] = ts
            return


def _write_md_logs(group, variant_ids, now, watch, signals, blocked, events,
                   fetch_errors):
    md = [f"# Test #2 signals grup {group} — {now.strftime('%Y-%m-%d %H:%M WIB')}",
          "",
          f"Universe: fixed top-200-USDT. Watchlist: {len(watch)} "
          f"(top 15 gainers + top 15 losers). Sinyal: {len(signals)}. "
          f"Diblokir: {len(blocked)}. Fetch error: {len(fetch_errors)}.",
          ""]
    for s in signals:
        md += [f"## [{s['variant']}] {s['symbol']} — {s['direction'].upper()}",
               f"- Entry (limit): **{s['entry']:.6g}** | SL: **{s['sl']:.6g}** "
               f"| TP (2R): **{s['tp']:.6g}** | risk {s['risk_pct']:.2f}%",
               f"- Sinyal: close {group} {s['signal_time_wib']} WIB; "
               f"body {s['body_frac']:.0%}, wick {s['wick_frac']:.0%}, "
               f"vol {s['vol_ratio_prev']:.2f}x prev; "
               f"24h: {s['chg_pct_24h']:+.2f}% | vol USDT 24j: "
               f"${s['vol_usdt_24h']:,}",
               ""]
    if not signals:
        md.append("Tidak ada sinyal baru pada run ini.")
    with open(os.path.join(WORKDIR, f"signals-{group}-{now.strftime('%Y-%m-%d')}.md"),
              "a") as f:
        f.write("\n".join(md) + "\n")

    log = os.path.join(WORKDIR, f"paper-log-{group}-{now.strftime('%Y-%m-%d')}.md")
    with open(log, "a") as f:
        f.write(f"\n## Run {now.strftime('%H:%M WIB')}\n")
        for e in events:
            f.write(f"- {e}\n")
        if not events:
            f.write("- Tidak ada event paper baru.\n")
        for vid in variant_ids:
            st = paper_stats(load_ledger(vid))
            f.write(f"- [{vid}] total {st['total_positions']} posisi | open "
                    f"{st['open']} | pending {st['pending']} | closed "
                    f"{st['closed']} | win rate "
                    f"{st['win_rate'] if st['win_rate'] is not None else '-'}% | "
                    f"total {st['total_R']}R | avg {st['avg_R']}R | "
                    f"equity {st['equity_current']} | blocked "
                    f"{st['blocked_n']} (max-open {st['blocked_maxopen_n']})\n")
