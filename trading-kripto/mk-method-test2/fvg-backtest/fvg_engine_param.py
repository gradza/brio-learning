#!/usr/bin/env python3
"""Backtest T2-5 — GRID PARAMETER (RESEARCH ONLY).

Salinan fvg_engine.py (28 Nov 2026) + parameterisasi untuk grid 30 Nov 2026.
fvg_engine.py ASLI TIDAK DIUBAH (dipakai live). Bedanya hanya: OTE_LO/OTE_HI,
SWEEP_DIST_ATR, TP_FIXED_R, NARROW_SL_BUFFER sebagai global modul, dan
find_voids memakai MIN_WIDTH_ATR global saat dipanggil (bukan default
terikat waktu definisi). Dengan nilai default, perilaku IDENTIK dengan
fvg_engine.py (diverifikasi: B-5d@4h dan N-5b@4h harus cocok trade-level
dengan sensitivity_fillwindow.json).

Spec (otoritas utama): RENCANA-T2-5-FVG-4H-15M.md revisi v3, 28 Nov 2026.
12 kombinasi, 2 arm:
  sempit (PDF): N-5a / N-5a+1H / N-5b / N-5b+1H
  luas (post):  B-5a / B-5b / B-5c / B-5d  x  1H off/on
Pelabelan (koreksi Melatix 28 Nov 08:46 WIB): FVG murni PDF = VOID (N-5b);
N-5a (ketat 3 candle) = pembanding textbook ICT, bukan versi PDF.
N-5b+1H = PDF + modifikasi filter 1H.

Data: Binance UM klines, dipakai ulang dari own-method-v3/engine_v3
(tidak diubah). Walk-forward IS 2024 / OOS Jan-Okt 2025. Fee 0,04%
dilaporkan terpisah (tidak dipotong dari outcome_R).
Stdlib only. No API keys, no trading.

Konvensi anti-lookahead (A-T1): backtest dievaluasi per candle 15M yang
SUDAH close. Semua state TF-atas (4H/1H) yang dipakai pada langkah candle
15M ber-open-time ts adalah state per close-time candle 15M itu
(ts+900000): candle 4H/1H yang close-nya <= ts+900000 sudah diketahui.
Entry hanya dari pola yang terbentuk pada close candle sebelumnya; fill
hanya pada candle-candle SETELAH candle pembentuk pola (jendela 4 candle).
SL menang atas TP bila keduanya kena pada candle yang sama (konservatif,
konvensi v3). Fill limit dimodelkan pada harga limit (bukan harga gap).
"""
import bisect
import json
import math
import os
import sys
from collections import Counter, defaultdict, deque
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE_V3 = os.path.abspath(os.path.join(
    HERE, "..", "..", "own-method-v3", "engine_v3"))
sys.path.insert(0, ENGINE_V3)
import backtest as B
import own_rules as R

SYMBOLS = B.SYMBOLS
WINDOW_START = B.WINDOW_START
IS_END = B.IS_END
WINDOW_END = B.WINDOW_END
MS_15M = 900000
MS_1H = 3600000
MS_4H = 4 * 3600000
FILL_WINDOW = 4           # 4 x 15M = 1 jam (spec)
PATTERN_WINDOW = 8        # 8 x 15M = 2 jam (spec)
TIMEOUT_MS = 48 * 3600000
TIMEOUT_MODE = "fixed"    # "fixed" | "conditional" (sensitivitas timeout).
# Mode conditional: saat deadline tercapai, cek profit gate (R berjalan
# > 0) + tren masih searah (bias 4H + EMA21-15M untuk narrow, bias 4H +
# swept level untuk broad). Bila lolos, deadline += TIMEOUT_EXT_MS
# (maks TIMEOUT_EXT_MAX kali); bila gagal, tutup sebagai "timeout".
# Mode fixed = perilaku asli (timeout keras TIMEOUT_MS sejak fill).
TIMEOUT_EXT_MS = 24 * 3600000
TIMEOUT_EXT_MAX = 2
TP_FLOOR_R = 1.5          # arm luas: TP pool < 1,5R -> skip
SL_BUFFER = 0.0025        # 0,25% di luar swept level (arm luas)
MIN_WIDTH_ATR = 0.5       # lebar minimum FVG/void (spec)
MAX_VOID_SPAN = 8         # void: span candle 3..8
POOL_LOOKBACK_4H = 20     # pool 4H: 20 candle terakhir
CAP_MAX_OPEN = 10         # cap max-open per varian (spec)
RISK_PCT = 0.5
TP_R_NARROW = 3.0         # TP arm sempit (spec §2.2.6); diubah hanya untuk
                          # analisis sensitivitas TP=2R (di luar 12 kombinasi)
# --- parameter grid 30 Nov 2026 (default = baseline live/backtest) ---
OTE_LO = 0.618           # zona OTE: retracement bawah (entry, long)
OTE_HI = 0.79            # zona OTE: retracement atas (invalidasi, long)
SWEEP_DIST_ATR = 0.5     # jarak maks sweep ke pool 4H agar "di level kunci"
TP_FIXED_R = None        # None = TP pool 4H (baseline); angka = TP tetap xR
NARROW_SL_BUFFER = 0.0   # buffer SL arm sempit (fraksi harga, di luar swing)
DAYS_IS = 366             # 2024 kabisat
DAYS_OOS = 304            # Jan-Okt 2025

# ------------------------------------------------------------------ voids
def find_voids(candles, atr, min_width_atr=None,
               max_span=MAX_VOID_SPAN):
    if min_width_atr is None:
        min_width_atr = MIN_WIDTH_ATR  # dibaca saat dipanggil (grid)
    """Liquidity void (definisi luas Melatix 28 Nov 07:39 WIB): lubang harga
    yang ditinggalkan satu gerakan searah beberapa candle.
    Bull: low[j] > high[i0], dengan i0 = candle sebelum run monoton naik
    yang berakhir di j (run dibatasi max_span candle), span j-i0 dalam
    [3, max_span], lebar >= min_width_atr * ATR[j]. Bear: cermin.
    Formasi = candle j (baru diketahui saat candle j close). Satu void per
    (j, arah). (A-V1: run monoton diukur dari close; i0 = awal run, dibatasi
    max_span — lihat REPORT.md.)
    """
    out = []
    n = len(candles)
    for j in range(3, n):
        a = atr[j]
        if a is None:
            continue
        # --- bull: run close non-turun berakhir di j
        s = j
        while s > 0 and s > j - max_span and candles[s]["c"] >= candles[s - 1]["c"]:
            s -= 1
        i0 = max(s - 1, j - max_span)
        if j - i0 >= 3 and candles[j]["l"] > candles[i0]["h"]:
            w = candles[j]["l"] - candles[i0]["h"]
            if w >= min_width_atr * a:
                out.append({"i": i0, "j": j, "kind": "bull",
                            "lo": candles[i0]["h"], "hi": candles[j]["l"],
                            "width": w, "form_i": j})
        # --- bear: run close non-naik berakhir di j
        s = j
        while s > 0 and s > j - max_span and candles[s]["c"] <= candles[s - 1]["c"]:
            s -= 1
        i0 = max(s - 1, j - max_span)
        if j - i0 >= 3 and candles[j]["h"] < candles[i0]["l"]:
            w = candles[i0]["l"] - candles[j]["h"]
            if w >= min_width_atr * a:
                out.append({"i": i0, "j": j, "kind": "bear",
                            "lo": candles[j]["h"], "hi": candles[i0]["l"],
                            "width": w, "form_i": j})
    return out


def _fill_index_4h(fvgs, h4):
    """Untuk tiap FVG/void 4H: indeks candle 4H pertama SETELAH formasi yang
    mengisi penuh gap itu (bull: low <= lo; bear: high >= hi). None bila
    tidak pernah terisi sampai akhir data."""
    for f in fvgs:
        f["fill_i"] = None
        for k in range(f["form_i"] + 1, len(h4)):
            if f["kind"] == "bull" and h4[k]["l"] <= f["lo"]:
                f["fill_i"] = k
                break
            if f["kind"] == "bear" and h4[k]["h"] >= f["hi"]:
                f["fill_i"] = k
                break


def compute_bias4h(h4, swings):
    """Bias 4H per indeks candle (arm luas, spec §2.3.1): dari 2 swing high
    dan 2 swing low terakhir yang sudah terkonfirmasi (idx <= i-2).
    HH+HL = long; LH+LL = short; selain itu None (tidak jelas -> sit out)."""
    highs = [s for s in swings if s["kind"] == "high"]
    lows = [s for s in swings if s["kind"] == "low"]
    out = [None] * len(h4)
    hp = lp = 0
    for i in range(len(h4)):
        while hp < len(highs) and highs[hp]["i"] <= i - 2:
            hp += 1
        while lp < len(lows) and lows[lp]["i"] <= i - 2:
            lp += 1
        if hp >= 2 and lp >= 2:
            h1, h2 = highs[hp - 2]["price"], highs[hp - 1]["price"]
            l1, l2 = lows[lp - 2]["price"], lows[lp - 1]["price"]
            if h2 > h1 and l2 > l1:
                out[i] = "long"
            elif h2 < h1 and l2 < l1:
                out[i] = "short"
    return out


# ------------------------------------------------------------------ precompute
def precompute(sym):
    """Muat candle + hitung semua indikator/pola per simbol SEKALI (dipakai
    ulang oleh ke-12 pass kombinasi)."""
    d, miss = {}, []
    for iv in ("4h", "1h", "15m"):
        d[iv], m = B.load_series(sym, iv)
        miss += m
    h4, h1, c15 = d["4h"], d["1h"], d["15m"]
    ema50_h1 = R.ema([c["c"] for c in h1], 50)
    ema21_15 = R.ema([c["c"] for c in c15], 21)  # cek tren timeout kondisional
    atr_h4 = R.atr(h4)
    atr_15 = R.atr(c15)
    sw_h4 = R.swing_fractals(h4)
    sw_15 = R.swing_fractals(c15)
    # FVG ketat 3 candle (lebar >= 0,5 ATR TF-nya); form_i = candle ke-3.
    fvg4h = []
    for f in R.find_fvgs(h4):
        if atr_h4[f["i"]] is not None and (f["hi"] - f["lo"]) >= MIN_WIDTH_ATR * atr_h4[f["i"]]:
            fvg4h.append({**f, "form_i": f["i"]})
    fvg15 = []
    for f in R.find_fvgs(c15):
        if atr_15[f["i"]] is not None and (f["hi"] - f["lo"]) >= MIN_WIDTH_ATR * atr_15[f["i"]]:
            fvg15.append({**f, "form_i": f["i"]})
    void4h = find_voids(h4, atr_h4)
    void15 = find_voids(c15, atr_15)
    _fill_index_4h(fvg4h, h4)
    _fill_index_4h(void4h, h4)
    bias4h = compute_bias4h(h4, sw_h4)
    # pola 15M per indeks formasi (lookup O(1) di loop utama)
    fvg15_by_idx = defaultdict(list)
    for f in fvg15:
        fvg15_by_idx[f["form_i"]].append({**f, "ptype": "strict"})
    void15_by_idx = defaultdict(list)
    for f in void15:
        void15_by_idx[f["form_i"]].append({**f, "ptype": "void"})
    return {
        "sym": sym, "h4": h4, "h1": h1, "c15": c15,
        "ema50_h1": ema50_h1, "ema21_15": ema21_15,
        "atr_h4": atr_h4, "atr_15": atr_15,
        "sw_h4": sw_h4, "sw_15": sw_15,
        "fvg4h_strict": fvg4h, "fvg4h_void": void4h,
        "fvg15_by_idx": dict(fvg15_by_idx),
        "void15_by_idx": dict(void15_by_idx),
        "bias4h": bias4h,
        "h4_closes": [c["ts"] + MS_4H for c in h4],
        "h1_closes": [c["ts"] + MS_1H for c in h1],
        "c15_by_ts": {c["ts"]: c for c in c15},
        "c15_idx": {c["ts"]: k for k, c in enumerate(c15)},
        "missing": miss,
    }


def load_all():
    pre, missing_all = {}, []
    for sym in SYMBOLS:
        pre[sym] = precompute(sym)
        missing_all += pre[sym]["missing"]
        p = pre[sym]
        print(f"  {sym}: 4h={len(p['h4'])} 1h={len(p['h1'])} 15m={len(p['c15'])} "
              f"fvg4hS={len(p['fvg4h_strict'])} fvg4hV={len(p['fvg4h_void'])} "
              f"fvg15S={sum(len(v) for v in p['fvg15_by_idx'].values())} "
              f"void15={sum(len(v) for v in p['void15_by_idx'].values())}",
              flush=True)
    return pre, missing_all


def build_timeline(pre):
    return sorted({c["ts"] for sym in SYMBOLS for c in pre[sym]["c15"]
                   if WINDOW_START.timestamp() * 1000 <= c["ts"]
                   < WINDOW_END.timestamp() * 1000})


# ------------------------------------------------------------------ helpers
def h1_agrees(p, h1_i, direction):
    """Filter 1H (spec §2.1): candle 1H terakhir yang sudah close berada di
    sisi bias dari EMA50-1H. Mengembalikan (ok, reason)."""
    if h1_i < 0 or h1_i >= len(p["h1"]):
        return False, "h1_no_candle"
    e = p["ema50_h1"][h1_i]
    if e is None:
        return False, "h1_no_ema"
    c = p["h1"][h1_i]["c"]
    if direction == "long":
        return (c > e), ("h1_ok" if c > e else "h1_blocked")
    return (c < e), ("h1_ok" if c < e else "h1_blocked")


def _trend_still_ok(pos, candle, tctx):
    """Cek tren saat deadline timeout (kondisional). Semua input dari
    candle yang sudah close + state as-of-close (A-T1): bias 4H per
    pointer terakhir, EMA21-15M (termasuk close candle ini — sama seperti
    konvensi engine yang lain), swept level dari posisi. Tanpa lookahead.
    Narrow: bias 4H masih searah DAN close 15M di sisi benar EMA21.
    Broad: bias 4H masih searah DAN close di sisi benar swept level."""
    d = pos["direction"]
    if tctx.get("bias") != d:
        return False
    if tctx["arm"] == "narrow":
        e = tctx.get("ema21")
        if e is None:
            return False
        return candle["c"] > e if d == "long" else candle["c"] < e
    lvl = tctx.get("sweep_level")
    if lvl is None:
        return False
    return candle["c"] > lvl if d == "long" else candle["c"] < lvl


def _timeout_check(pos, candle, ts, tctx):
    """Satu cek timeout kondisional pada candle ts. Mengembalikan
    (closed, outcome_R, reason) seperti update_position. Dipanggil hanya
    bila TIMEOUT_MODE == "conditional" dan tctx diberikan."""
    if ts <= pos["deadline_ms"]:
        return False, None, None
    d = pos["direction"]
    signed = ((candle["c"] - pos["entry"]) if d == "long"
              else (pos["entry"] - candle["c"])) / pos["risk"]
    if pos.get("r_at_first_check") is None:
        pos["r_at_first_check"] = round(signed, 4)
    # 1. profit gate: R berjalan harus > 0
    if signed <= 0:
        pos["timeout_fail"] = "profit_gate"
        return True, round(signed, 4), "timeout"
    # 2. tren masih searah
    if not _trend_still_ok(pos, candle, tctx):
        pos["timeout_fail"] = "trend"
        return True, round(signed, 4), "timeout"
    # 3. batas perpanjangan
    if pos["extensions"] >= TIMEOUT_EXT_MAX:
        pos["timeout_fail"] = "max_ext"
        return True, round(signed, 4), "timeout"
    pos["extensions"] += 1
    pos["deadline_ms"] += TIMEOUT_EXT_MS
    return False, None, None


def update_position(pos, candle, ts, tctx=None):
    """Update posisi terbuka pada satu candle 15M. Mengembalikan
    (closed, outcome_R, reason) atau (False, None, None).
    SL menang atas TP (konservatif); timeout dicek setelah SL/TP.
    Mode fixed (default, tctx None): timeout keras TIMEOUT_MS sejak
    fill — perilaku asli, tidak berubah. Mode conditional (tctx diberikan
    dan TIMEOUT_MODE == "conditional"): _timeout_check."""
    d = pos["direction"]
    two_r = pos["entry"] + 2 * pos["risk"] if d == "long" else pos["entry"] - 2 * pos["risk"]
    if d == "long":
        if candle["h"] >= two_r:
            pos["touched_2r"] = True
        sl_hit = candle["l"] <= pos["sl"]
        tp_hit = candle["h"] >= pos["tp"]
    else:
        if candle["l"] <= two_r:
            pos["touched_2r"] = True
        sl_hit = candle["h"] >= pos["sl"]
        tp_hit = candle["l"] <= pos["tp"]
    if sl_hit:
        return True, -1.0, "sl"
    if tp_hit:
        return True, pos["tp_r"], "tp"
    if TIMEOUT_MODE == "conditional" and tctx is not None:
        return _timeout_check(pos, candle, ts, tctx)
    if ts - pos["entry_ts"] > TIMEOUT_MS:
        signed = ((candle["c"] - pos["entry"]) if d == "long"
                  else (pos["entry"] - candle["c"])) / pos["risk"]
        return True, round(signed, 4), "timeout"
    return False, None, None


def finish_trade(trades, diag, pos, ts, exit_price, outcome, reason):
    trades.append({**pos, "exit_ts": ts, "exit_price": exit_price,
                   "outcome_R": outcome, "reason": reason,
                   "hold_hours": round((ts - pos["entry_ts"]) / 3600000, 2),
                   "period": "IS" if pos["entry_ts"] < IS_END.timestamp() * 1000 else "OOS"})
    diag[f"exit_{reason}"] += 1


# ------------------------------------------------------------------ narrow arm
def _new_dir_state():
    return {"phase": "idle", "touch_idx": None, "swing_ext": None,
            "pend": None}


def run_narrow(pre, timeline, combo):
    """Satu pass arm sempit (PDF) untuk satu kombinasi.
    combo: {"tag", "fvg_type": "strict"|"void", "h1": bool}.
    Alur per simbol per arah (long/short): FVG 4H aktif (terbaru, belum
    terisi) -> sentuhan (wick masuk zona) -> FVG 15M baru searah dalam 8
    candle -> [filter 1H] -> pending limit tepi dekat (fill 1 jam) ->
    posisi (SL swing low/high kaki return, TP 3R, timeout 48 jam)."""
    fvg_type = combo["fvg_type"]
    use_h1 = combo["h1"]
    trades = []
    diag = Counter()
    entries = {"IS": 0, "OOS": 0}
    state = {}
    for sym in SYMBOLS:
        p = pre[sym]
        fvg4h = p["fvg4h_strict"] if fvg_type == "strict" else p["fvg4h_void"]
        pat_by_idx = p["fvg15_by_idx"] if fvg_type == "strict" else p["void15_by_idx"]
        state[sym] = {
            "h4_i": -1, "h1_i": -1, "fvg4h": fvg4h,
            "pat_by_idx": pat_by_idx,
            "bull4h": [f for f in fvg4h if f["kind"] == "bull"],
            "bear4h": [f for f in fvg4h if f["kind"] == "bear"],
            "ptr": {"long": 0, "short": 0},
            "active": {"long": None, "short": None},
            "in_zone": {"long": False, "short": False},
            "ds": {"long": _new_dir_state(), "short": _new_dir_state()},
            "pos": None,
        }
    for ts in timeline:
        for sym in SYMBOLS:
            p = pre[sym]
            st = state[sym]
            candle = p["c15_by_ts"].get(ts)
            if candle is None:
                continue
            i15 = p["c15_idx"][ts]
            # --- majukan pointer 4H (as-of-close, A-T1)
            h4_changed = False
            while (st["h4_i"] + 1 < len(p["h4_closes"])
                   and p["h4_closes"][st["h4_i"] + 1] <= ts + MS_15M):
                st["h4_i"] += 1
                h4_changed = True
            if h4_changed:
                for direction, kind, lst_key in (
                        ("long", "bull", "bull4h"), ("short", "bear", "bear4h")):
                    lst = st[lst_key]
                    old_ptr = st["ptr"][direction]
                    ptr = old_ptr
                    while ptr < len(lst) and lst[ptr]["form_i"] <= st["h4_i"]:
                        ptr += 1
                    st["ptr"][direction] = ptr
                    old_f = st["active"][direction]
                    new_f = old_f
                    if ptr > old_ptr:
                        # FVG baru terbentuk -> jadi aktif (belum terisi
                        # menurut definisi pada saat formasi)
                        new_f = lst[ptr - 1]
                    elif old_f is not None and old_f["fill_i"] is not None \
                            and old_f["fill_i"] <= st["h4_i"]:
                        # aktif lama terisi -> cari yang terbaru yang belum
                        new_f = None
                        for f in reversed(lst[:ptr]):
                            if f["fill_i"] is None or f["fill_i"] > st["h4_i"]:
                                new_f = f
                                break
                    if new_f is not old_f:
                        if old_f is not None and st["ds"][direction]["phase"] in ("touched", "pending"):
                            diag["fvg_superseded"] += 1
                        st["active"][direction] = new_f
                        st["ds"][direction] = _new_dir_state()
                        st["in_zone"][direction] = False
            # --- majukan pointer 1H (as-of-close)
            while (st["h1_i"] + 1 < len(p["h1_closes"])
                   and p["h1_closes"][st["h1_i"] + 1] <= ts + MS_15M):
                st["h1_i"] += 1
            # --- posisi terbuka
            if st["pos"] is not None:
                if TIMEOUT_MODE == "conditional":
                    bias = p["bias4h"][st["h4_i"]] if st["h4_i"] >= 0 else None
                    tctx = {"arm": "narrow", "bias": bias,
                            "ema21": p["ema21_15"][i15], "sweep_level": None}
                    closed, outcome, reason = update_position(
                        st["pos"], candle, ts, tctx)
                else:
                    closed, outcome, reason = update_position(st["pos"], candle, ts)
                if closed:
                    finish_trade(trades, diag, st["pos"], ts, candle["c"],
                                 outcome, reason)
                    st["pos"] = None
                continue
            # --- per arah
            for direction in ("long", "short"):
                ds = st["ds"][direction]
                fvg = st["active"][direction]
                kind = "bull" if direction == "long" else "bear"
                # overlap zona FVG 4H (untuk deteksi sentuhan)
                overlap = (fvg is not None and candle["l"] <= fvg["hi"]
                           and candle["h"] >= fvg["lo"])
                touch_event = overlap and not st["in_zone"][direction]
                st["in_zone"][direction] = overlap
                if ds["phase"] == "pending":
                    pend = ds["pend"]
                    # invalidasi anchor: close 15M menembus ujung jauh FVG 4H
                    # (A-N1: gap 4H terisi penuh -> premis setup hilang)
                    if fvg is None or (direction == "long" and candle["c"] < fvg["lo"]) \
                            or (direction == "short" and candle["c"] > fvg["hi"]):
                        diag["anchor_invalidated"] += 1
                        st["ds"][direction] = _new_dir_state()
                        continue
                    # invalidasi pola: close menembus zona FVG 15M
                    if (direction == "long" and candle["c"] < pend["pat_lo"]) \
                            or (direction == "short" and candle["c"] > pend["pat_hi"]):
                        diag["invalidated"] += 1
                        st["ds"][direction] = _new_dir_state()
                        continue
                    touched = (candle["l"] <= pend["entry"] if direction == "long"
                               else candle["h"] >= pend["entry"])
                    if touched:
                        period = "IS" if ts < IS_END.timestamp() * 1000 else "OOS"
                        entries[period] += 1
                        diag["fills"] += 1
                        st["pos"] = {
                            "combo": combo["tag"], "symbol": sym,
                            "direction": direction, "entry_ts": ts,
                            "entry": pend["entry"], "sl": pend["sl"],
                            "tp": pend["tp"], "risk": pend["risk"],
                            "tp_r": TP_R_NARROW, "touched_2r": False,
                            "deadline_ms": ts + TIMEOUT_MS, "extensions": 0,
                            "r_at_first_check": None, "timeout_fail": None,
                            "fvg4h_lo": fvg["lo"], "fvg4h_hi": fvg["hi"],
                            "fvg4h_form_ts": p["h4"][fvg["form_i"]]["ts"],
                            "touch_ts": pend["touch_ts"],
                            "pat_lo": pend["pat_lo"], "pat_hi": pend["pat_hi"],
                            "pat_form_ts": pend["pat_form_ts"],
                            "sl_orig": pend["sl"],
                        }
                        other = "short" if direction == "long" else "long"
                        if st["ds"][other]["phase"] == "pending":
                            diag["pend_cancel_other_fill"] += 1
                            st["ds"][other] = _new_dir_state()
                        st["ds"][direction] = _new_dir_state()
                        break
                    if i15 > pend["deadline_idx"]:
                        diag["fill_expired"] += 1
                        st["ds"][direction] = _new_dir_state()
                    continue
                if ds["phase"] == "touched":
                    if fvg is None:
                        st["ds"][direction] = _new_dir_state()
                        continue
                    if direction == "long":
                        ds["swing_ext"] = min(ds["swing_ext"], candle["l"])
                    else:
                        ds["swing_ext"] = max(ds["swing_ext"], candle["h"])
                    if (direction == "long" and candle["c"] < fvg["lo"]) \
                            or (direction == "short" and candle["c"] > fvg["hi"]):
                        diag["anchor_invalidated"] += 1
                        st["ds"][direction] = _new_dir_state()
                        continue
                    if i15 > ds["touch_idx"] + PATTERN_WINDOW:
                        diag["window_expired"] += 1
                        st["ds"][direction] = _new_dir_state()
                        continue
                    pat = None
                    for cand in st["pat_by_idx"].get(i15, []):
                        # FVG 15M BARU: formasi setelah sentuhan (A-N2)
                        if cand["kind"] == kind and cand["form_i"] > ds["touch_idx"]:
                            pat = cand
                            break
                    if pat is None:
                        continue
                    diag["patterns_formed"] += 1
                    if use_h1:
                        ok, why = h1_agrees(p, st["h1_i"], direction)
                        if not ok:
                            diag[why] += 1
                            continue
                    if direction == "long":
                        entry, sl = pat["hi"], ds["swing_ext"]
                        if NARROW_SL_BUFFER:
                            sl = sl * (1 - NARROW_SL_BUFFER)
                    else:
                        entry, sl = pat["lo"], ds["swing_ext"]
                        if NARROW_SL_BUFFER:
                            sl = sl * (1 + NARROW_SL_BUFFER)
                    risk = entry - sl if direction == "long" else sl - entry
                    if risk <= 0:
                        diag["bad_risk"] += 1
                        continue
                    ds["phase"] = "pending"
                    ds["pend"] = {
                        "entry": entry, "sl": sl, "risk": risk,
                        "tp": entry + TP_R_NARROW * risk if direction == "long"
                        else entry - TP_R_NARROW * risk,
                        "pat_lo": pat["lo"], "pat_hi": pat["hi"],
                        "pat_form_ts": p["c15"][pat["form_i"]]["ts"],
                        "touch_ts": p["c15"][ds["touch_idx"]]["ts"],
                        "deadline_idx": i15 + FILL_WINDOW,
                    }
                    continue
                # idle: deteksi sentuhan
                if fvg is None:
                    continue
                if touch_event:
                    ds["phase"] = "touched"
                    ds["touch_idx"] = i15
                    ds["swing_ext"] = (candle["l"] if direction == "long"
                                       else candle["h"])
                    diag["touches"] += 1
    open_left = sum(1 for st in state.values() if st["pos"] is not None)
    return {"trades": trades, "diagnostics": dict(diag),
            "entries": entries, "open_left": open_left}


# ------------------------------------------------------------------ broad arm
def run_broad(pre, timeline, combo):
    """Satu pass arm luas (post) untuk satu kombinasi.
    combo: {"tag", "pattern": "strict"|"void"|"ob"|"ote", "h1": bool}.
    Alur per simbol: bias 4H (HH+HL / LH+LL, selain itu sit out) ->
    sweep 15M di level kunci (wick ambil swing ekstrem berlawanan, lalu
    close kembali; level harus dalam 0,5 ATR(4H) dari pool 4H) -> pola
    entry 15M dalam 8 candle (FVG ketat/void, OB, atau OTE 0,618-0,79) ->
    [filter 1H] -> pending limit tepi dekat (fill 1 jam) -> posisi
    (SL swept level + 0,25%, TP pool 4H berlawanan terdekat, skip bila
    < 1,5R, timeout 48 jam)."""
    pattern = combo["pattern"]
    use_h1 = combo["h1"]
    trades = []
    diag = Counter()
    entries = {"IS": 0, "OOS": 0}
    tp_r_offered = []
    tp_r_entered = []
    state = {}
    for sym in SYMBOLS:
        p = pre[sym]
        pat_by_idx = None
        if pattern == "strict":
            pat_by_idx = p["fvg15_by_idx"]
        elif pattern == "void":
            pat_by_idx = p["void15_by_idx"]
        state[sym] = {
            "h4_i": -1, "h1_i": -1, "bias": None,
            "pat_by_idx": pat_by_idx,
            "highs4": [s for s in p["sw_h4"] if s["kind"] == "high"],
            "lows4": [s for s in p["sw_h4"] if s["kind"] == "low"],
            "hp4": 0, "lp4": 0,
            "recent_highs": deque(), "recent_lows": deque(),
            "sw15": p["sw_15"], "sp15": 0,
            "last_hi": None, "last_lo": None,
            "prev_hi": None, "prev_lo": None,
            "phase": "idle", "sweep": None,
            "swept_pending": False, "sweep_ref": None,
            "sweep_broken": False,  # harga close menembus swept level
                                    # setelah sweep (diagnostik, A-B3)
            "run": None, "pend": None, "pos": None,
            "steps_total": 0, "steps_bias_none": 0,
        }
    for ts in timeline:
        for sym in SYMBOLS:
            p = pre[sym]
            st = state[sym]
            candle = p["c15_by_ts"].get(ts)
            if candle is None:
                continue
            i15 = p["c15_idx"][ts]
            # --- majukan pointer 4H; bias + pool ikut berubah
            prev_bias = st["bias"]
            h4_changed = False
            while (st["h4_i"] + 1 < len(p["h4_closes"])
                   and p["h4_closes"][st["h4_i"] + 1] <= ts + MS_15M):
                st["h4_i"] += 1
                h4_changed = True
            if h4_changed:
                st["bias"] = p["bias4h"][st["h4_i"]] if st["h4_i"] >= 0 else None
                # pool 4H: swing terkonfirmasi (idx <= h4_i-2) dalam 20 candle
                while st["hp4"] < len(st["highs4"]) and st["highs4"][st["hp4"]]["i"] <= st["h4_i"] - 2:
                    st["recent_highs"].append((st["highs4"][st["hp4"]]["i"],
                                               st["highs4"][st["hp4"]]["price"]))
                    st["hp4"] += 1
                while st["lp4"] < len(st["lows4"]) and st["lows4"][st["lp4"]]["i"] <= st["h4_i"] - 2:
                    st["recent_lows"].append((st["lows4"][st["lp4"]]["i"],
                                              st["lows4"][st["lp4"]]["price"]))
                    st["lp4"] += 1
                while st["recent_highs"] and st["recent_highs"][0][0] < st["h4_i"] - POOL_LOOKBACK_4H:
                    st["recent_highs"].popleft()
                while st["recent_lows"] and st["recent_lows"][0][0] < st["h4_i"] - POOL_LOOKBACK_4H:
                    st["recent_lows"].popleft()
                if prev_bias is not None and st["bias"] != prev_bias:
                    if st["phase"] in ("swept", "pending"):
                        diag["bias_flipped"] += 1
                    st["phase"] = "idle"
                    st["sweep"] = None
                    st["swept_pending"] = False
                    st["run"] = None
                    st["pend"] = None
            # --- majukan pointer 1H
            while (st["h1_i"] + 1 < len(p["h1_closes"])
                   and p["h1_closes"][st["h1_i"] + 1] <= ts + MS_15M):
                st["h1_i"] += 1
            # --- majukan swing 15M terkonfirmasi (idx <= i15-2); daftar
            # sw15 tercampur high/low, jadi satu pointer tunggal.
            while st["sp15"] < len(st["sw15"]) \
                    and st["sw15"][st["sp15"]]["i"] <= i15 - 2:
                s = st["sw15"][st["sp15"]]
                if s["kind"] == "high":
                    st["prev_hi"], st["last_hi"] = st["last_hi"], s["price"]
                else:
                    st["prev_lo"], st["last_lo"] = st["last_lo"], s["price"]
                st["sp15"] += 1
            st["steps_total"] += 1
            if st["bias"] is None:
                st["steps_bias_none"] += 1
            # --- posisi terbuka
            if st["pos"] is not None:
                if TIMEOUT_MODE == "conditional":
                    tctx = {"arm": "broad", "bias": st["bias"], "ema21": None,
                            "sweep_level": st["pos"]["sweep_level"]}
                    closed, outcome, reason = update_position(
                        st["pos"], candle, ts, tctx)
                else:
                    closed, outcome, reason = update_position(st["pos"], candle, ts)
                if closed:
                    finish_trade(trades, diag, st["pos"], ts, candle["c"],
                                 outcome, reason)
                    st["pos"] = None
                continue
            direction = st["bias"]
            # --- diagnostik A-B3: close menembus swept level setelah sweep
            # (spec TIDAK menjadikan ini invalidasi; hanya dicatat)
            if st["phase"] in ("swept", "pending") and st["sweep"] is not None \
                    and not st["sweep_broken"]:
                lvl = st["sweep"]["level"]
                if (direction == "long" and candle["c"] < lvl) \
                        or (direction == "short" and candle["c"] > lvl):
                    st["sweep_broken"] = True
                    diag["sweep_level_broken_after"] += 1
            # --- pending
            if st["phase"] == "pending":
                pend = st["pend"]
                if (direction == "long" and candle["c"] < pend["inv_level"]) \
                        or (direction == "short" and candle["c"] > pend["inv_level"]):
                    diag["invalidated"] += 1
                    st["phase"] = "idle"
                    st["pend"] = None
                    continue
                touched = (candle["l"] <= pend["entry"] if direction == "long"
                           else candle["h"] >= pend["entry"])
                if touched:
                    period = "IS" if ts < IS_END.timestamp() * 1000 else "OOS"
                    entries[period] += 1
                    diag["fills"] += 1
                    if pend.get("sweep_broken"):
                        diag["fills_after_break"] += 1
                    tp_r_entered.append(pend["tp_r"])
                    st["pos"] = {
                        "combo": combo["tag"], "symbol": sym,
                        "direction": direction, "entry_ts": ts,
                        "entry": pend["entry"], "sl": pend["sl"],
                        "tp": pend["tp"], "risk": pend["risk"],
                        "tp_r": pend["tp_r"], "touched_2r": False,
                        "deadline_ms": ts + TIMEOUT_MS, "extensions": 0,
                        "r_at_first_check": None, "timeout_fail": None,
                        "sweep_broken_before_entry": bool(pend.get("sweep_broken")),
                        "sweep_level": pend["sweep_level"],
                        "sweep_ts": pend["sweep_ts"],
                        "pat_lo": pend["pat_lo"], "pat_hi": pend["pat_hi"],
                        "pat_form_ts": pend["pat_form_ts"],
                        "pattern": pend["pattern"],
                        "sl_orig": pend["sl"],
                    }
                    st["phase"] = "idle"
                    st["pend"] = None
                    st["sweep"] = None
                    st["run"] = None
                    continue
                if i15 > pend["deadline_idx"]:
                    diag["fill_expired"] += 1
                    st["phase"] = "idle"
                    st["pend"] = None
                continue
            # --- menunggu pola setelah sweep
            if st["phase"] == "swept":
                if i15 > st["sweep"]["idx"] + PATTERN_WINDOW:
                    diag["pattern_timeout"] += 1
                    st["phase"] = "idle"
                    st["sweep"] = None
                    st["run"] = None
                    continue
                made = False
                if pattern in ("strict", "void"):
                    pat = None
                    for cand in st["pat_by_idx"].get(i15, []):
                        if cand["kind"] == ("bull" if direction == "long" else "bear") \
                                and cand["form_i"] > st["sweep"]["idx"]:
                            pat = cand
                            break
                    if pat is not None:
                        diag["patterns_formed"] += 1
                        if direction == "long":
                            entry, inv = pat["hi"], pat["lo"]
                        else:
                            entry, inv = pat["lo"], pat["hi"]
                        made = _broad_try_pending(p, st, diag, combo, direction,
                                                  entry, inv, pat["lo"], pat["hi"],
                                                  ts, i15, tp_r_offered)
                elif pattern == "ob":
                    made = _broad_ob_step(p, st, diag, combo, direction,
                                          candle, i15, ts, tp_r_offered)
                elif pattern == "ote":
                    made = _broad_ote_step(p, st, diag, combo, direction,
                                           candle, i15, ts, tp_r_offered)
                if made:
                    st["phase"] = "pending"
                continue
            # --- idle: deteksi sweep
            if direction is None:
                continue
            ref = st["last_lo"] if direction == "long" else st["last_hi"]
            if ref is None:
                continue
            if not st["swept_pending"]:
                if (direction == "long" and candle["l"] < ref) \
                        or (direction == "short" and candle["h"] > ref):
                    st["swept_pending"] = True
                    st["sweep_ref"] = ref
            if st["swept_pending"]:
                ref = st["sweep_ref"]
                if (direction == "long" and candle["c"] > ref) \
                        or (direction == "short" and candle["c"] < ref):
                    # sweep terkonfirmasi -> cek level kunci (pool 4H)
                    atr4 = p["atr_h4"][st["h4_i"]] if st["h4_i"] >= 0 else None
                    pools = st["recent_lows"] if direction == "long" else st["recent_highs"]
                    if atr4 is None:
                        diag["sweep_no_atr"] += 1
                        st["swept_pending"] = False
                    else:
                        near = any(abs(ref - pr) <= SWEEP_DIST_ATR * atr4 for _, pr in pools)
                        if near:
                            diag["sweeps"] += 1
                            st["phase"] = "swept"
                            st["sweep"] = {"level": ref, "idx": i15,
                                           "dir": direction}
                            st["swept_pending"] = False
                            st["sweep_broken"] = False
                            st["run"] = None
                        else:
                            diag["sweep_not_at_key"] += 1
                            st["swept_pending"] = False
                elif (direction == "long" and candle["c"] < ref) \
                        or (direction == "short" and candle["c"] > ref):
                    diag["sweep_breakdown"] += 1
                    st["swept_pending"] = False
    open_left = sum(1 for st in state.values() if st["pos"] is not None)
    sitout = {s: (state[s]["steps_bias_none"], state[s]["steps_total"])
              for s in SYMBOLS}
    return {"trades": trades, "diagnostics": dict(diag),
            "entries": entries, "open_left": open_left,
            "tp_r_offered": tp_r_offered, "tp_r_entered": tp_r_entered,
            "sitout_steps": sitout}


def _broad_try_pending(p, st, diag, combo, direction, entry, inv_level,
                       pat_lo, pat_hi, ts, i15, tp_r_offered):
    """Bangun pending entry arm luas: filter 1H -> SL swept level -> TP pool.
    Mengembalikan True bila pending dibuat (st['pend'] terisi)."""
    if combo["h1"]:
        ok, why = h1_agrees(p, st["h1_i"], direction)
        if not ok:
            diag[why] += 1
            return False
    lvl = st["sweep"]["level"]
    if direction == "long":
        sl = lvl * (1 - SL_BUFFER)
        risk = entry - sl
    else:
        sl = lvl * (1 + SL_BUFFER)
        risk = sl - entry
    if risk <= 0:
        diag["bad_risk"] += 1
        return False
    if direction == "long":
        cands = [pr for _, pr in st["recent_highs"] if pr > entry]
        tp = min(cands) if cands else None
    else:
        cands = [pr for _, pr in st["recent_lows"] if pr < entry]
        tp = max(cands) if cands else None
    if tp is None:
        diag["no_tp_pool"] += 1
        return False
    tp_r = abs(tp - entry) / risk
    tp_r_offered.append(round(tp_r, 3))
    if TP_FIXED_R is not None:
        # TP tetap: pool hanya wajib ADA (gate eksistensi), TP tidak ikut pool
        tp = entry + TP_FIXED_R * risk if direction == "long" \
            else entry - TP_FIXED_R * risk
        tp_r = TP_FIXED_R
    elif tp_r < TP_FLOOR_R:
        diag["tp_floor_skip"] += 1
        return False
    st["pend"] = {
        "entry": entry, "sl": sl, "risk": risk, "tp": tp, "tp_r": round(tp_r, 4),
        "inv_level": inv_level, "pat_lo": pat_lo, "pat_hi": pat_hi,
        "sweep_level": lvl, "sweep_ts": p["c15"][st["sweep"]["idx"]]["ts"],
        "pat_form_ts": ts,
        "pattern": combo["pattern"],
        "sweep_broken": st["sweep_broken"],
        "deadline_idx": i15 + FILL_WINDOW,
    }
    return True


def _broad_ob_step(p, st, diag, combo, direction, candle, i15, ts,
                   tp_r_offered):
    """Satu langkah pola OB: lacak displacement run; saat run mulai, cari OB
    (candle berlawanan arah terakhir sebelum run, maks 8 candle ke belakang,
    A-B2) lalu coba buat pending. Mengembalikan True bila pending dibuat."""
    prev_c = p["c15"][i15 - 1]["c"] if i15 >= 1 else None
    if prev_c is None:
        return False
    if st["run"] is None:
        starts = (candle["c"] > prev_c) if direction == "long" else (candle["c"] < prev_c)
        if not starts:
            return False
        st["run"] = {"start_idx": i15, "high": candle["h"], "low": candle["l"]}
        # cari OB: candle berlawanan arah terakhir sebelum run
        ob = None
        for k in range(i15 - 1, max(st["sweep"]["idx"] - 4, i15 - 8) - 1, -1):
            ck = p["c15"][k]
            if (direction == "long" and ck["c"] < ck["o"]) \
                    or (direction == "short" and ck["c"] > ck["o"]):
                ob = ck
                break
        if ob is None:
            diag["ob_not_found"] += 1
            st["phase"] = "idle"
            st["sweep"] = None
            st["run"] = None
            return False
        diag["patterns_formed"] += 1
        if direction == "long":
            entry, inv = ob["h"], ob["l"]
        else:
            entry, inv = ob["l"], ob["h"]
        return _broad_try_pending(p, st, diag, combo, direction, entry, inv,
                                  ob["l"], ob["h"], ts, i15, tp_r_offered)
    # run berjalan: update ekstrem, cek akhir run
    st["run"]["high"] = max(st["run"]["high"], candle["h"])
    st["run"]["low"] = min(st["run"]["low"], candle["l"])
    ends = (candle["c"] <= prev_c) if direction == "long" else (candle["c"] >= prev_c)
    if ends:
        st["run"] = None  # run baru bisa mulai lagi dalam jendela
    return False


def _broad_ote_step(p, st, diag, combo, direction, candle, i15, ts,
                    tp_r_offered):
    """Satu langkah pola OTE: lacak displacement run; saat run berakhir,
    bentuk zona Fib 0,618-0,79 dari kaki sweep->run high lalu coba pending.
    Mengembalikan True bila pending dibuat."""
    prev_c = p["c15"][i15 - 1]["c"] if i15 >= 1 else None
    if prev_c is None:
        return False
    if st["run"] is None:
        starts = (candle["c"] > prev_c) if direction == "long" else (candle["c"] < prev_c)
        if not starts:
            return False
        st["run"] = {"start_idx": i15, "high": candle["h"], "low": candle["l"]}
        return False
    st["run"]["high"] = max(st["run"]["high"], candle["h"])
    st["run"]["low"] = min(st["run"]["low"], candle["l"])
    ends = (candle["c"] <= prev_c) if direction == "long" else (candle["c"] >= prev_c)
    if not ends:
        return False
    run_high, run_low = st["run"]["high"], st["run"]["low"]
    st["run"] = None
    lvl = st["sweep"]["level"]
    if direction == "long":
        leg = run_high - lvl
        if leg <= 0:
            diag["ote_bad_leg"] += 1
            return False
        zone_hi = run_high - OTE_LO * leg
        zone_lo = run_high - OTE_HI * leg
        entry, inv = zone_hi, zone_lo
    else:
        leg = lvl - run_low
        if leg <= 0:
            diag["ote_bad_leg"] += 1
            return False
        zone_lo = run_low + OTE_LO * leg
        zone_hi = run_low + OTE_HI * leg
        entry, inv = zone_lo, zone_hi
    diag["patterns_formed"] += 1
    return _broad_try_pending(p, st, diag, combo, direction, entry, inv,
                              zone_lo, zone_hi, ts, i15, tp_r_offered)


# ------------------------------------------------------------------ dispatcher
COMBOS = [
    {"tag": "N-5a", "arm": "narrow", "fvg_type": "strict", "h1": False},
    {"tag": "N-5a+1H", "arm": "narrow", "fvg_type": "strict", "h1": True},
    {"tag": "N-5b", "arm": "narrow", "fvg_type": "void", "h1": False},
    {"tag": "N-5b+1H", "arm": "narrow", "fvg_type": "void", "h1": True},
    {"tag": "B-5a", "arm": "broad", "pattern": "strict", "h1": False},
    {"tag": "B-5a+1H", "arm": "broad", "pattern": "strict", "h1": True},
    {"tag": "B-5b", "arm": "broad", "pattern": "void", "h1": False},
    {"tag": "B-5b+1H", "arm": "broad", "pattern": "void", "h1": True},
    {"tag": "B-5c", "arm": "broad", "pattern": "ob", "h1": False},
    {"tag": "B-5c+1H", "arm": "broad", "pattern": "ob", "h1": True},
    {"tag": "B-5d", "arm": "broad", "pattern": "ote", "h1": False},
    {"tag": "B-5d+1H", "arm": "broad", "pattern": "ote", "h1": True},
]


def run_combo(pre, timeline, combo):
    if combo["arm"] == "narrow":
        return run_narrow(pre, timeline, combo)
    return run_broad(pre, timeline, combo)
