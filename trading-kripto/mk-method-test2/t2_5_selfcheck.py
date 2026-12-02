#!/usr/bin/env python3
"""Self-check sintetis T2-5 — 16 checks.

Pola entry tiap varian terbentuk/terblokir sesuai aturan. Diferensial vs
backtest fvg_engine.py (12 kombinasi, 28 Nov 2026): replay live harus
menghasilkan event yang SAMA (direction/entry/SL/TP/pat_form_ts) dengan trade
backtest pada data sintetis yang sama. Backtest adalah otoritas definisi
(plan v3 §2 + REPORT.md §7); bila replay dan backtest berbeda, itu bug port.

Skenario sintetis: candle dibuat dari close + spread 0,2 (o=c, h=c+0,2,
l=c-0,2), kecuali candle sweep yang di-override wick-nya. Semua ts dalam
UTC, T0 = 28 Nov 2026 00:00 UTC.

Jalankan:  python3 t2_5_selfcheck.py   (atau: python3 -m t2_5_engine)
"""
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "fvg-backtest"))
import t2_5_engine as E
import fvg_engine as F
import own_rules as R

MS15 = 900000
MS1H = 3600000
MS4H = 14400000
T0 = int(datetime(2026, 11, 28, tzinfo=timezone.utc).timestamp() * 1000)


# ------------------------------------------------------------------ helpers
def mk(closes, ts0, ms, spread=0.2, vol=100.0):
    """Candles dari daftar close: o=c, h=c+spread, l=c-spread."""
    return [{"ts": ts0 + i * ms, "o": c, "h": c + spread, "l": c - spread,
             "c": c, "v": vol} for i, c in enumerate(closes)]


def build_pre(sym, h4, h1, c15):
    """Dict pre gaya fvg_engine.precompute (tanpa load Binance)."""
    ema50_h1 = R.ema([c["c"] for c in h1], 50)
    atr_h4 = R.atr(h4)
    atr_15 = R.atr(c15)
    sw_h4 = R.swing_fractals(h4)
    sw_15 = R.swing_fractals(c15)
    fvg4h = []
    for f in R.find_fvgs(h4):
        if atr_h4[f["i"]] is not None and (f["hi"] - f["lo"]) \
                >= F.MIN_WIDTH_ATR * atr_h4[f["i"]]:
            fvg4h.append({**f, "form_i": f["i"]})
    fvg15 = []
    for f in R.find_fvgs(c15):
        if atr_15[f["i"]] is not None and (f["hi"] - f["lo"]) \
                >= F.MIN_WIDTH_ATR * atr_15[f["i"]]:
            fvg15.append({**f, "form_i": f["i"]})
    void4h = F.find_voids(h4, atr_h4)
    void15 = F.find_voids(c15, atr_15)
    F._fill_index_4h(fvg4h, h4)
    F._fill_index_4h(void4h, h4)
    bias4h = F.compute_bias4h(h4, sw_h4)
    fvg15_by_idx = defaultdict(list)
    for f in fvg15:
        fvg15_by_idx[f["form_i"]].append({**f, "ptype": "strict"})
    void15_by_idx = defaultdict(list)
    for f in void15:
        void15_by_idx[f["form_i"]].append({**f, "ptype": "void"})
    return {
        "sym": sym, "h4": h4, "h1": h1, "c15": c15,
        "ema50_h1": ema50_h1, "atr_h4": atr_h4, "atr_15": atr_15,
        "sw_h4": sw_h4, "sw_15": sw_15,
        "fvg4h_strict": fvg4h, "fvg4h_void": void4h,
        "fvg15_by_idx": dict(fvg15_by_idx),
        "void15_by_idx": dict(void15_by_idx),
        "bias4h": bias4h,
        "h4_closes": [c["ts"] + MS4H for c in h4],
        "h1_closes": [c["ts"] + MS1H for c in h1],
        "c15_by_ts": {c["ts"]: c for c in c15},
        "c15_idx": {c["ts"]: k for k, c in enumerate(c15)},
        "missing": [],
    }


def _patch_bt():
    """Monkeypatch global backtest ke jendela sintetis + 1 simbol."""
    old = (F.SYMBOLS, F.WINDOW_START, F.WINDOW_END, F.IS_END)
    F.SYMBOLS = ["TEST"]
    F.WINDOW_START = datetime(2026, 11, 28, tzinfo=timezone.utc)
    F.WINDOW_END = datetime(2026, 12, 5, tzinfo=timezone.utc)
    F.IS_END = datetime(2026, 11, 28, tzinfo=timezone.utc)
    return old


def run_bt_narrow(pre, use_h1):
    old = _patch_bt()
    try:
        tl = F.build_timeline({"TEST": pre})
        return F.run_narrow({"TEST": pre}, tl,
                            {"tag": "N-5b", "fvg_type": "void", "h1": use_h1})
    finally:
        F.SYMBOLS, F.WINDOW_START, F.WINDOW_END, F.IS_END = old


def run_bt_broad(pre, use_h1):
    old = _patch_bt()
    try:
        tl = F.build_timeline({"TEST": pre})
        return F.run_broad({"TEST": pre}, tl,
                           {"tag": "B-5d", "pattern": "ote", "h1": use_h1})
    finally:
        F.SYMBOLS, F.WINDOW_START, F.WINDOW_END, F.IS_END = old


def ev_key(ev):
    return (ev["direction"], round(ev["entry"], 6), round(ev["sl"], 6),
            round(ev["tp"], 6), ev["pat_form_ts"])


def trade_key(tr):
    return (tr["direction"], round(tr["entry"], 6), round(tr["sl"], 6),
            round(tr["tp"], 6), tr["pat_form_ts"])


def fresh_ledger(variant):
    """Ledger kosong in-memory (TIDAK menyentuh file ledger asli)."""
    cfg = E.VARIANTS[variant]
    return {"variant": variant, "arm": cfg["arm"],
            "pattern": cfg.get("pattern") or cfg.get("fvg_type"),
            "h1_filter": cfg["h1"], "method_id": cfg["method_id"],
            "method_slug": cfg["slug"],
            "fill_window_h": E.FILL_WINDOW_CANDLES * 0.25,
            "fill_window_candles_15m": E.FILL_WINDOW_CANDLES,
            "risk_pct_per_trade": E.RISK_PCT, "cap_max_open": E.CAP_MAX_OPEN,
            "universe": "selfcheck", "created": "selfcheck",
            "positions": [], "blocked": [],
            "equity": {"start": E.EQUITY_START, "current": E.EQUITY_START,
                       "peak": E.EQUITY_START, "mdd_pct": 0.0},
            "mdd_R_chrono": 0.0}


# ------------------------------------------------------------------ skenario arm sempit
def narrow_arrays(h1_mode="pass", after="flat", second_void=False):
    """4H: flat 100, run naik idx20-24 (void [100.2, 102.2] form_i=24),
    ekor menurun (tidak ada void baru, void aktif tidak terisi) — kecuali
    second_void=True (run lanjut ke 103.0, void baru form_i=25).
    15M: flat 103, sentuhan idx16 (101.5), pola void idx20 (entry 102.3,
    SL swing low 100.8, TP 106.8). 1H: flat 101 + ekor naik (pass) / turun
    (block) di k56-59."""
    h4_closes = [100.0] * 20 + [100.0, 100.6, 101.2, 101.8, 102.4]
    if second_void:
        h4_closes += [103.0] * 5
    else:
        h4_closes += [102.0, 101.6, 101.2, 100.8, 100.6]
    h4 = mk(h4_closes, T0, MS4H)
    base = [103.0] * 16 + [101.5, 101.0, 101.5, 102.0, 102.5]
    # Candle fill idx21 = 102.45 (low 102.25): menyentuh entry 102.3 tapi
    # TIDAK overlap zona 4H [100.2, 102.2] — supaya tidak ada sentuhan ke-2
    # yang membentuk setup ke-2 (replay opsi (b) reset ke idle setelah emit;
    # backtest membeku saat posisi open — skenario ini mengisolasi 1 setup
    # agar perbandingan diferensial 1:1).
    if after == "flat":
        c15_closes = base + [103.0] * 79
    elif after == "fill":
        c15_closes = base + [102.45] + [103.0] * 78
    elif after == "fill_tp":
        c15_closes = base + [102.45, 103.0, 104.0, 105.0, 106.0, 107.0] \
            + [107.0] * 73
    elif after == "anchor_invalid":
        c15_closes = base + [99.5] + [103.0] * 78
    elif after == "late":
        # sentuhan idx16, pola baru terbentuk idx27 (> 16+8) -> 0 event
        c15_closes = ([103.0] * 16 + [101.5] + [101.2] * 8
                      + [101.0, 101.5, 102.0, 102.5] + [103.0] * 71)
    elif after == "before":
        # void 15M terbentuk idx19 TANPA sentuhan (di atas zona 4H),
        # sentuhan baru idx20, lalu tidak ada pola dalam 8 candle -> 0 event
        c15_closes = ([103.0] * 16 + [103.5, 104.0, 104.5, 105.0]
                      + [101.5] + [101.2] * 8 + [103.0] * 71)
    else:
        raise ValueError(after)
    c15 = mk(c15_closes, T0 + 96 * MS1H, MS15)
    tail = ([101.5, 102.0, 102.5, 103.0] if h1_mode == "pass"
            else [100.5, 100.0, 99.5, 99.0])
    h1 = mk([101.0] * 56 + tail + [tail[-1]] * 20, T0 + 41 * MS1H, MS1H)
    return h4, h1, c15


# ------------------------------------------------------------------ skenario arm luas
def broad_arrays(h1_mode="pass", after="flat", bias="long"):
    """4H: osilasi naik lambat (swing high/low naik, bias long, pool
    high 112.2/115.2/118.2, pool low 105.8/108.8/111.8 per h4_i=39) —
    kecuali bias='none' (flat 100, bias None -> sit out).
    15M: flat 116, swing low 111.8 (dip idx92), sweep idx95, run OTE
    idx96-100 (entry 112.72, SL 111.52, TP pool 115.2, tp_r 2.07)."""
    if bias == "none":
        h4 = mk([100.0] * 45, T0, MS4H)
    else:
        h4_closes = ([100.0] * 10
                     + [102, 104, 106, 105, 104, 103, 105, 107, 109, 108,
                        107, 106, 108, 110, 112, 111, 110, 109, 111, 113,
                        115, 114, 113, 112, 114, 116, 118, 117, 116, 115,
                        117, 119, 121, 120, 119])
        h4 = mk(h4_closes, T0, MS4H)
    if after == "notkey":
        # swing low 100.0 — jauh dari semua pool (5.8 dari 105.8) -> bukan
        # level kunci -> 0 event
        c15_closes = ([116.0] * 90 + [112, 106, 100.2, 106, 112]
                      + [101, 102, 103, 104, 105, 104.5] + [104.5] * 18)
        c15 = mk(c15_closes, T0 + 135 * MS1H, MS15)
        c15[95]["l"] = 99.7
        c15[95]["c"] = 100.5
    elif after == "floor":
        # run BESAR: leg 8.4 -> entry 115.01, risk 3.49, TP 115.2 -> tp_r
        # 0.05 < 1.5 -> tp_floor_skip
        c15_closes = ([116.0] * 90 + [115, 113.5, 112, 113.5, 115]
                      + [113, 115, 117, 119, 120, 119.5] + [119.5] * 18)
        c15 = mk(c15_closes, T0 + 135 * MS1H, MS15)
        c15[95]["l"] = 111.5
        c15[95]["c"] = 112.5
    else:
        run = [113, 113.5, 114, 114, 114, 113.8]
        if after == "fill_tp":
            tail = [112.5, 113, 114, 115, 115.5] + [115.5] * 13
        else:
            tail = [114.0] * 18
        c15_closes = ([116.0] * 90 + [115, 113.5, 112, 113.5, 115]
                      + run + tail)
        c15 = mk(c15_closes, T0 + 135 * MS1H, MS15)
        c15[95]["l"] = 111.5
        c15[95]["c"] = 112.5
    tail1h = ([113.5, 114, 114.5, 115, 115.5, 116] if h1_mode == "pass"
              else [112.5, 112, 111.5, 111, 110.5, 110])
    h1 = mk([113.0] * 74 + tail1h, T0 + 80 * MS1H, MS1H)
    return h4, h1, c15


# ------------------------------------------------------------------ checks
def _ok(name, cond, detail=""):
    return (name, bool(cond), detail)


def check_01_void_bull():
    h4, _, _ = narrow_arrays()
    atr = R.atr(h4)
    voids = F.find_voids(h4, atr)
    v = [x for x in voids if x["kind"] == "bull" and x["form_i"] == 24]
    good = len(v) == 1 and abs(v[0]["lo"] - 100.2) < 1e-9 \
        and abs(v[0]["hi"] - 102.2) < 1e-9
    return _ok("01 void bull ditemukan lo/hi benar",
               good, f"voids@24={v}")


def check_02_void_bear():
    h4 = mk([100.0] * 10 + [100.0, 99.4, 98.8, 98.2, 97.6], T0, MS4H)
    atr = R.atr(h4)
    voids = F.find_voids(h4, atr)
    v = [x for x in voids if x["kind"] == "bear" and x["form_i"] == 14]
    good = len(v) == 1 and abs(v[0]["lo"] - 97.8) < 1e-9 \
        and abs(v[0]["hi"] - 99.8) < 1e-9
    return _ok("02 void bear ditemukan lo/hi benar",
               good, f"voids@14={v}")


def check_03_void_too_narrow():
    h4 = mk([100.0] * 10 + [100.0, 100.1, 100.2, 100.3, 100.4], T0, MS4H)
    atr = R.atr(h4)
    voids = [x for x in F.find_voids(h4, atr) if x["kind"] == "bull"]
    return _ok("03 void terlalu sempit (<0.5 ATR) ditolak",
               len(voids) == 0, f"bull voids={voids}")


def check_04_void_span_cap():
    closes = [100.0] * 5 + [100.6 + 0.6 * k for k in range(12)]
    h4 = mk(closes, T0, MS4H)
    atr = R.atr(h4)
    voids = [x for x in F.find_voids(h4, atr)
             if x["kind"] == "bull" and x["form_i"] == 16]
    good = len(voids) == 1 and (voids[0]["j"] - voids[0]["i"]) == 8
    return _ok("04 void span dibatasi 8 candle",
               good, f"voids@16={voids}")


def check_05_narrow_valid():
    h4, h1, c15 = narrow_arrays(after="fill_tp")
    prep = E.prepare_symbol(h4, h1, c15)
    evs, bls = E.replay_narrow(prep, False, [], 0)
    pre = build_pre("TEST", h4, h1, c15)
    bt = run_bt_narrow(pre, False)
    good = len(evs) == 1 and len(bt["trades"]) == 1 \
        and ev_key(evs[0]) == trade_key(bt["trades"][0])
    ev = evs[0] if evs else {}
    good = good and abs(ev.get("entry", 0) - 102.3) < 1e-9 \
        and abs(ev.get("sl", 0) - 100.8) < 1e-9 \
        and abs(ev.get("tp", 0) - 106.8) < 1e-9
    return _ok("05 narrow long valid: replay == backtest, entry=pat hi, "
               "SL=swing low, TP 3R",
               good, f"events={evs} trades={bt['trades']}")


def check_06_narrow_late():
    h4, h1, c15 = narrow_arrays(after="late")
    prep = E.prepare_symbol(h4, h1, c15)
    evs, _ = E.replay_narrow(prep, False, [], 0)
    pre = build_pre("TEST", h4, h1, c15)
    bt = run_bt_narrow(pre, False)
    good = len(evs) == 0 and len(bt["trades"]) == 0 \
        and bt["diagnostics"].get("window_expired", 0) >= 1
    return _ok("06 narrow pola >8 candle setelah sentuhan -> 0 event",
               good, f"events={evs} diag={dict(bt['diagnostics'])}")


def check_07_narrow_before():
    h4, h1, c15 = narrow_arrays(after="before")
    prep = E.prepare_symbol(h4, h1, c15)
    evs, _ = E.replay_narrow(prep, False, [], 0)
    pre = build_pre("TEST", h4, h1, c15)
    bt = run_bt_narrow(pre, False)
    good = len(evs) == 0 and len(bt["trades"]) == 0
    return _ok("07 narrow pola sebelum sentuhan -> 0 event",
               good, f"events={evs} trades={bt['trades']}")


def check_08_narrow_h1_blocks():
    h4, h1, c15 = narrow_arrays(h1_mode="block", after="fill_tp")
    prep = E.prepare_symbol(h4, h1, c15)
    evs, bls = E.replay_narrow(prep, True, [], 0)
    pre = build_pre("TEST", h4, h1, c15)
    bt = run_bt_narrow(pre, True)
    good = len(evs) == 0 and len(bt["trades"]) == 0 \
        and any(b["reason"] == "h1_blocked" for b in bls) \
        and bt["diagnostics"].get("h1_blocked", 0) >= 1
    return _ok("08 narrow filter 1H memblokir -> h1_blocked, 0 event",
               good, f"events={evs} blocked={bls} "
               f"diag={dict(bt['diagnostics'])}")


def check_09_narrow_fills():
    h4, h1, c15 = narrow_arrays(after="fill")
    prep = E.prepare_symbol(h4, h1, c15)
    evs, _ = E.replay_narrow(prep, False, [], 0)
    if len(evs) != 1:
        return _ok("09 narrow pending fill dalam 16 candle", False,
                   f"events={evs}")
    led = fresh_ledger("N-5b")
    led["positions"].append(E._position_from_event(
        "N-5b", "TEST", "TEST-USDT-SWAP", evs[0]))
    E.ledger_update("N-5b", led, {"TEST": prep}, [],
                    c15[-1]["ts"] + MS15)
    p = led["positions"][0]
    good = p["status"] == "open" and p["fill_ts"] == c15[21]["ts"]
    return _ok("09 narrow pending fill dalam 16 candle -> open di candle "
               "yang benar",
               good, f"status={p['status']} fill_ts={p.get('fill_ts')} "
               f"expected={c15[21]['ts']}")


def check_10_narrow_expires():
    h4, h1, c15 = narrow_arrays(after="flat")
    prep = E.prepare_symbol(h4, h1, c15)
    evs, _ = E.replay_narrow(prep, False, [], 0)
    if len(evs) != 1:
        return _ok("10 narrow pending expired setelah 16 candle", False,
                   f"events={evs}")
    led = fresh_ledger("N-5b")
    led["positions"].append(E._position_from_event(
        "N-5b", "TEST", "TEST-USDT-SWAP", evs[0]))
    E.ledger_update("N-5b", led, {"TEST": prep}, [],
                    c15[-1]["ts"] + MS15)
    p = led["positions"][0]
    good = p["status"] == "expired" and p["close_ts"] == c15[37]["ts"]
    return _ok("10 narrow pending expired setelah 16 candle",
               good, f"status={p['status']} close_ts={p.get('close_ts')} "
               f"expected={c15[37]['ts']}")


def check_11_narrow_anchor_invalid():
    h4, h1, c15 = narrow_arrays(after="anchor_invalid")
    prep = E.prepare_symbol(h4, h1, c15)
    evs, _ = E.replay_narrow(prep, False, [], 0)
    if len(evs) != 1:
        return _ok("11 narrow invalidasi anchor -> cancelled", False,
                   f"events={evs}")
    led = fresh_ledger("N-5b")
    led["positions"].append(E._position_from_event(
        "N-5b", "TEST", "TEST-USDT-SWAP", evs[0]))
    E.ledger_update("N-5b", led, {"TEST": prep}, [],
                    c15[-1]["ts"] + MS15)
    p = led["positions"][0]
    good = p["status"] == "cancelled" \
        and p["close_reason"] == "anchor_invalidated" \
        and p["close_ts"] == c15[21]["ts"]
    return _ok("11 narrow invalidasi anchor -> cancelled anchor_invalidated",
               good, f"status={p['status']} reason={p.get('close_reason')} "
               f"close_ts={p.get('close_ts')}")


def check_12_narrow_superseded():
    h4, h1, c15 = narrow_arrays(after="flat", second_void=True)
    prep = E.prepare_symbol(h4, h1, c15)
    evs, _ = E.replay_narrow(prep, False, [], 0)
    if len(evs) != 1:
        return _ok("12 narrow void 4H baru -> cancelled fvg_superseded",
                   False, f"events={evs}")
    led = fresh_ledger("N-5b")
    led["positions"].append(E._position_from_event(
        "N-5b", "TEST", "TEST-USDT-SWAP", evs[0]))
    E.ledger_update("N-5b", led, {"TEST": prep}, [],
                    c15[-1]["ts"] + MS15)
    p = led["positions"][0]
    good = p["status"] == "cancelled" \
        and p["close_reason"] == "fvg_superseded"
    return _ok("12 narrow void 4H baru -> cancelled fvg_superseded",
               good, f"status={p['status']} reason={p.get('close_reason')} "
               f"close_ts={p.get('close_ts')}")


def check_13_broad_valid():
    h4, h1, c15 = broad_arrays(after="fill_tp")
    prep = E.prepare_symbol(h4, h1, c15)
    evs, bls = E.replay_broad(prep, False, [], 0)
    pre = build_pre("TEST", h4, h1, c15)
    bt = run_bt_broad(pre, False)
    good = len(evs) == 1 and len(bt["trades"]) == 1 \
        and ev_key(evs[0]) == trade_key(bt["trades"][0])
    ev = evs[0] if evs else {}
    good = good and abs(ev.get("entry", 0) - 112.7168) < 1e-6 \
        and abs(ev.get("sl", 0) - 111.5205) < 1e-6 \
        and abs(ev.get("tp", 0) - 115.2) < 1e-9 \
        and abs(ev.get("tp_r", 0) - 2.0758) < 1e-3
    return _ok("13 broad OTE valid: replay == backtest, entry=0.618, "
               "SL=swept+buffer, TP=pool terdekat",
               good, f"events={evs} trades={bt['trades']}")


def check_14_broad_tp_floor():
    h4, h1, c15 = broad_arrays(after="floor")
    prep = E.prepare_symbol(h4, h1, c15)
    evs, bls = E.replay_broad(prep, False, [], 0)
    pre = build_pre("TEST", h4, h1, c15)
    bt = run_bt_broad(pre, False)
    good = len(evs) == 0 and len(bt["trades"]) == 0 \
        and any(b["reason"] == "tp_floor_skip" for b in bls)
    return _ok("14 broad TP pool <1.5R -> tp_floor_skip, 0 event",
               good, f"events={evs} blocked={bls} "
               f"trades={bt['trades']}")


def check_15_broad_not_key():
    h4, h1, c15 = broad_arrays(after="notkey")
    prep = E.prepare_symbol(h4, h1, c15)
    evs, _ = E.replay_broad(prep, False, [], 0)
    pre = build_pre("TEST", h4, h1, c15)
    bt = run_bt_broad(pre, False)
    good = len(evs) == 0 and len(bt["trades"]) == 0
    return _ok("15 broad sweep bukan di level kunci -> 0 event",
               good, f"events={evs} trades={bt['trades']}")


def check_16_broad_bias_none():
    h4, h1, c15 = broad_arrays(bias="none")
    prep = E.prepare_symbol(h4, h1, c15)
    evs, _ = E.replay_broad(prep, False, [], 0)
    pre = build_pre("TEST", h4, h1, c15)
    bt = run_bt_broad(pre, False)
    good = len(evs) == 0 and len(bt["trades"]) == 0
    return _ok("16 broad bias 4H tidak jelas -> sit out, 0 event",
               good, f"events={evs} trades={bt['trades']}")


CHECKS = [
    check_01_void_bull, check_02_void_bear, check_03_void_too_narrow,
    check_04_void_span_cap, check_05_narrow_valid, check_06_narrow_late,
    check_07_narrow_before, check_08_narrow_h1_blocks,
    check_09_narrow_fills, check_10_narrow_expires,
    check_11_narrow_anchor_invalid, check_12_narrow_superseded,
    check_13_broad_valid, check_14_broad_tp_floor,
    check_15_broad_not_key, check_16_broad_bias_none,
]


def run_all():
    """Jalankan ke-16 check. save_ledger dipatch no-op supaya tidak ada
    tulisan ke file ledger asli."""
    real_save = E.save_ledger
    E.save_ledger = lambda variant, led: None
    n_ok = 0
    try:
        for fn in CHECKS:
            try:
                name, ok, detail = fn()
            except Exception as e:  # noqa: BLE001
                name, ok, detail = fn.__name__, False, f"EXCEPTION: {e!r}"
            print(f"[{'OK ' if ok else 'FAIL'}] {name}")
            if not ok and detail:
                print(f"       {detail}")
            n_ok += 1 if ok else 0
    finally:
        E.save_ledger = real_save
    print(f"[t2-5 self-check] {n_ok}/{len(CHECKS)} lolos")
    return n_ok, len(CHECKS)


if __name__ == "__main__":
    n_ok, n_total = run_all()
    raise SystemExit(0 if n_ok == n_total else 1)
