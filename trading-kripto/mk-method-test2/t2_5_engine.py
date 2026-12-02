#!/usr/bin/env python3
"""T2-5 forward test — Atif Hussain FVG 4H-15M (4 varian).

GO disetujui Melatix 28 Nov 2026 10:34 WIB. Paper only.
Spec (otoritas): RENCANA-T2-5-FVG-4H-15M.md revisi v3 + §6 (fill window 4 jam,
durasi 28 Nov-2 Des 2026). Definisi pola = fvg_engine.py (backtest 12 kombinasi,
28 Nov 2026) — fungsi murni (find_voids, compute_bias4h, h1_agrees,
update_position) DIPAKAI LANGSUNG dari sana, bukan disalin, supaya definisi
tidak meleset. Yang ditulis ulang di sini hanya mesin live-nya (replay state
machine per run dari candle OKX yang di-fetch + ledger + monitoring).

Varian (4): B-5d (broad OTE, tanpa 1H), B-5d+1H, N-5b (narrow void, tanpa 1H),
N-5b+1H. Fill window 4 jam = 16 candle 15M (keputusan Melatix 28 Nov 10:34 WIB).
Timeout 48 jam dari fill. Risk 0,5%/trade. Cap max-open 10/varian (open +
pending_fill). Scan tiap 1 jam, backfill penuh (keputusan Melatix 28 Nov
10:47 WIB — granularitas 15M tetap dipakai buat entry/exit, frekuensi scan
yang dilonggarkan; scan :01, rekap :04). Universe fixed top-200 USDT
(snapshot 27 Nov 09:09 WIB, sama seperti Test #2).

Arsitektur live (beda dari backtest — backtest punya histori penuh, live tidak):
- Tiap run: fetch 15M (300) + 1H (100) + 4H (200) per simbol dari OKX publik.
- Per simbol: hitung indikator/pola SEKALI (prepare_symbol), lalu replay state
  machine PER VARIAN dari awal jendela 15M (75 jam). Replay itu fungsi murni
  dari candle — deterministik antar run.
- Replay hanya MENGEMIT pola yang terbentuk SETELAH candle 15M terakhir yang
  diproses run sebelumnya (state file signals_state_T25.json). Tiap run
  memproses SEMUA candle 15M yang close sejak run terakhir secara berurutan
  (backfill penuh — dengan scan 1 jam itu biasanya 4 candle), sehingga
  sinyal/fill/TP/SL tercatat di candle yang benar, identik dengan scan
  15 menit. Run pertama: hanya pola di candle 15M terakhir yang close
  (tanpa backfill histori — konvensi Test #2).
- Posisi yang sudah ada (ledger) membekukan deteksi sinyal selama posisinya
  open (frozen intervals) — cermin backtest yang membekukan state machine
  selama posisi open. Pending yang sudah ada di ledger tidak dibuat ulang
  (cek id deterministik + dedup).
- Perbedaan sadar vs backtest (didokumentasikan): replay TIDAK melacak pending
  yang di-emit sebagai state "pending" — setelah pola di-emit, state arah itu
  direset ke idle. Alasan: cap max-open adalah batas runtime, bukan bagian
  metode; bila pola terblokir cap, setup berikutnya yang sah adalah touch+pola
  berikutnya. Efek di ledger: pola yang terbentuk saat simbol sudah punya
  posisi dicatat blocked (symbol-already-open), tidak dibuat ganda.

Paper trading only — TIDAK ADA real trading, TIDAK ADA API key, TIDAK ADA order.
"""
import bisect
import json
import os
import sys
import time
from collections import Counter, defaultdict, deque
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "fvg-backtest"))
import test2_engine as T2
import fvg_engine as F
import own_rules as R

WORKDIR = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(WORKDIR, "runs")
MS_15M = 900000
MS_1H = 3600000
MS_4H = 4 * 3600000
WIB = timezone(timedelta(hours=7))

RISK_PCT = 0.005          # 0,5% per trade
CAP_MAX_OPEN = 10         # per varian (open + pending_fill)
EQUITY_START = 100.0
FILL_WINDOW_CANDLES = 16  # 4 jam = 16 x 15M (keputusan Melatix 28 Nov 10:34 WIB)
PATTERN_WINDOW = F.PATTERN_WINDOW   # 8 candle 15M = 2 jam (spec §2.2.3)
TIMEOUT_MS = F.TIMEOUT_MS           # 48 jam dari fill
TP_FLOOR_R = F.TP_FLOOR_R           # arm luas: TP pool < 1,5R -> skip
SL_BUFFER = F.SL_BUFFER             # 0,25% di luar swept level (arm luas)
MIN_WIDTH_ATR = F.MIN_WIDTH_ATR     # 0,5x ATR
TP_R_NARROW = 3.0                   # TP arm sempit (spec §2.2.6)
POSITION_MAX_HOURS = 48

# variant -> (arm, pattern/fvg_type, h1 filter, method Space id, slug)
VARIANTS = {
    "B-5d": {"arm": "broad", "pattern": "ote", "h1": False, "method_id": 16,
             "slug": "test-2-t2-5-b-5d-fvg-broad-ote-4h-15m"},
    "B-5d+1H": {"arm": "broad", "pattern": "ote", "h1": True, "method_id": 18,
                "slug": "test-2-t2-5-b-5d-1h-fvg-broad-ote-4h-15m-filter-1h"},
    "N-5b": {"arm": "narrow", "fvg_type": "void", "h1": False, "method_id": 17,
             "slug": "test-2-t2-5-n-5b-fvg-narrow-void-4h-15m"},
    "N-5b+1H": {"arm": "narrow", "fvg_type": "void", "h1": True, "method_id": 19,
                "slug": "test-2-t2-5-n-5b-1h-fvg-narrow-void-4h-15m-filter-1h"},
}

LEDGER_FILES = {
    "B-5d": "ledger_T2-5-B5d.json",
    "B-5d+1H": "ledger_T2-5-B5d1H.json",
    "N-5b": "ledger_T2-5-N5b.json",
    "N-5b+1H": "ledger_T2-5-N5b1H.json",
}


def wib_now():
    return datetime.now(WIB)


def ts_to_wib(ts_ms):
    return datetime.fromtimestamp(ts_ms / 1000, WIB).strftime("%Y-%m-%d %H:%M")


def iso_utc(ts_ms):
    return datetime.fromtimestamp(ts_ms / 1000, timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ")


# ------------------------------------------------------------------ precompute
def _fill_index_4h(fvgs, h4):
    """Untuk tiap void 4H: indeks candle 4H pertama SETELAH formasi yang
    mengisi penuh gap itu (bull: low <= lo; bear: high >= hi). None bila
    tidak pernah terisi. (Port dari fvg_engine._fill_index_4h.)"""
    for f in fvgs:
        f["fill_i"] = None
        for k in range(f["form_i"] + 1, len(h4)):
            if f["kind"] == "bull" and h4[k]["l"] <= f["lo"]:
                f["fill_i"] = k
                break
            if f["kind"] == "bear" and h4[k]["h"] >= f["hi"]:
                f["fill_i"] = k
                break


def _active_void_arrays(voids, n4):
    """Per arah: active[h4_i] = void terbaru yang terbentuk (form_i <= h4_i)
    dan belum terisi (fill_i None atau > h4_i); None bila tidak ada. Fallback
    ke void lebih tua yang belum terisi bila yang terbaru sudah terisi
    (cermin logika run_narrow di fvg_engine)."""
    bulls = [v for v in voids if v["kind"] == "bull"]
    bears = [v for v in voids if v["kind"] == "bear"]
    out = {}
    for kind, lst in (("bull", bulls), ("bear", bears)):
        arr = [None] * n4
        ptr = 0
        cur = None
        for i in range(n4):
            while ptr < len(lst) and lst[ptr]["form_i"] <= i:
                ptr += 1
            cur = None
            for v in reversed(lst[:ptr]):
                if v["fill_i"] is None or v["fill_i"] > i:
                    cur = v
                    break
            arr[i] = cur
        out[kind] = arr
    return out


def _pools_arrays(sw_h4, n4):
    """Per indeks 4H: pool high/low = swing terkonfirmasi (idx <= h4_i-2)
    dalam 20 candle 4H terakhir. (Port logika recent_highs/recent_lows
    run_broad di fvg_engine.)"""
    highs = [s for s in sw_h4 if s["kind"] == "high"]
    lows = [s for s in sw_h4 if s["kind"] == "low"]
    hi_arr, lo_arr = [], []
    for i in range(n4):
        hi_arr.append([s["price"] for s in highs
                       if s["i"] <= i - 2 and s["i"] >= i - F.POOL_LOOKBACK_4H])
        lo_arr.append([s["price"] for s in lows
                       if s["i"] <= i - 2 and s["i"] >= i - F.POOL_LOOKBACK_4H])
    return hi_arr, lo_arr


def prepare_symbol(h4, h1, c15):
    """Hitung indikator + pola per simbol SEKALI (dipakai ulang ke-4 replay).
    Mengembalikan dict prep dengan array yang diindeks per candle 15M/4H/1H."""
    ema50_h1 = R.ema([c["c"] for c in h1], 50)
    atr_h4 = R.atr(h4)
    atr_15 = R.atr(c15)
    sw_h4 = R.swing_fractals(h4)
    sw_15 = R.swing_fractals(c15)
    void4h = F.find_voids(h4, atr_h4)
    void15 = F.find_voids(c15, atr_15)
    _fill_index_4h(void4h, h4)
    bias4h = F.compute_bias4h(h4, sw_h4)
    void15_by_idx = defaultdict(list)
    for f in void15:
        void15_by_idx[f["form_i"]].append(f)
    pools_hi, pools_lo = _pools_arrays(sw_h4, len(h4))
    h4_closes = [c["ts"] + MS_4H for c in h4]
    h1_closes = [c["ts"] + MS_1H for c in h1]
    # indeks 4H/1H as-of-close untuk tiap candle 15M (A-T1): candle TF-atas
    # yang close-nya <= close candle 15M sudah diketahui.
    h4_idx, h1_idx = [], []
    for c in c15:
        close_ts = c["ts"] + MS_15M
        h4_idx.append(bisect.bisect_right(h4_closes, close_ts) - 1)
        h1_idx.append(bisect.bisect_right(h1_closes, close_ts) - 1)
    return {
        "h4": h4, "h1": h1, "c15": c15,
        "ema50_h1": ema50_h1, "atr_h4": atr_h4, "atr_15": atr_15,
        "sw_h4": sw_h4, "sw_15": sw_15,
        "void4h": void4h, "void15_by_idx": dict(void15_by_idx),
        "active_void": {"long": _active_void_arrays(void4h, len(h4))["bull"],
                        "short": _active_void_arrays(void4h, len(h4))["bear"]},
        "bias4h": bias4h, "pools_hi": pools_hi, "pools_lo": pools_lo,
        "h4_idx": h4_idx, "h1_idx": h1_idx,
        "h4_closes": h4_closes, "h1_closes": h1_closes,
    }


def _frozen_intervals(led, symbol):
    """Interval (fill_ts, close_ts|None) posisi varian+simbol yang sudah ada
    di ledger — deteksi sinyal dibekukan selama posisi open (cermin backtest).
    Posisi pending_fill TIDAK membekukan (state machine-nya sendiri yang
    menangani pending; guard symbol-already-open berlaku di pembuatan)."""
    out = []
    for p in led["positions"]:
        if p["symbol"] != symbol or p["status"] not in ("open", "closed"):
            continue
        if p.get("fill_ts") is None:
            continue
        out.append((p["fill_ts"], p.get("close_ts")))
    out.sort()
    return out


def _in_frozen(frozen, ts):
    for a, b in frozen:
        if a <= ts and (b is None or ts <= b):
            return True
        if a > ts:
            break
    return False


def _new_dir_state():
    return {"phase": "idle", "touch_idx": None, "swing_ext": None}


# ------------------------------------------------------------------ narrow arm
def replay_narrow(prep, use_h1, frozen, accept_from_ts):
    """Replay state machine arm sempit (PDF, void) di atas jendela 15M.
    Port setia run_narrow di fvg_engine.py — kecuali: setelah pola di-emit,
    state arah itu direset ke idle (bukan "pending"); pelacakan fill/invalidasi
    pending adalah tugas ledger_update, bukan replay (lihat docstring modul).
    Mengembalikan (events, blocked): events = kandidat pending dengan
    pat_form_ts > accept_from_ts; blocked = pola yang terbentuk tapi tidak
    jadi trade (alasan: h1_blocked / bad_risk)."""
    c15 = prep["c15"]
    events, blocked = [], []
    ds = {"long": _new_dir_state(), "short": _new_dir_state()}
    in_zone = {"long": False, "short": False}
    prev_active = {"long": None, "short": None}
    for i15, candle in enumerate(c15):
        ts = candle["ts"]
        h4_i = prep["h4_idx"][i15]
        h1_i = prep["h1_idx"][i15]
        if _in_frozen(frozen, ts):
            ds = {"long": _new_dir_state(), "short": _new_dir_state()}
            in_zone = {"long": False, "short": False}
            prev_active = {"long": None, "short": None}
            continue
        # active FVG 4H per arah; bila berganti (void baru terbentuk / yang
        # lama terisi) -> setup touched di arah itu batal (superseded).
        for direction in ("long", "short"):
            act = (prep["active_void"][direction][h4_i]
                   if h4_i >= 0 else None)
            prev = prev_active[direction]
            changed = ((act is None) != (prev is None)
                       or (act is not None and prev is not None
                           and act["form_i"] != prev["form_i"]))
            if changed and prev is not None \
                    and ds[direction]["phase"] == "touched":
                ds[direction] = _new_dir_state()
                in_zone[direction] = False
            prev_active[direction] = act
        for direction in ("long", "short"):
            d = ds[direction]
            fvg = prev_active[direction]
            kind = "bull" if direction == "long" else "bear"
            overlap = (fvg is not None and candle["l"] <= fvg["hi"]
                       and candle["h"] >= fvg["lo"])
            touch_event = overlap and not in_zone[direction]
            in_zone[direction] = overlap
            if d["phase"] == "touched":
                if fvg is None:
                    ds[direction] = _new_dir_state()
                    continue
                if direction == "long":
                    d["swing_ext"] = min(d["swing_ext"], candle["l"])
                else:
                    d["swing_ext"] = max(d["swing_ext"], candle["h"])
                # invalidasi anchor: close 15M menembus ujung jauh FVG 4H
                if (direction == "long" and candle["c"] < fvg["lo"]) \
                        or (direction == "short" and candle["c"] > fvg["hi"]):
                    ds[direction] = _new_dir_state()
                    continue
                if i15 > d["touch_idx"] + PATTERN_WINDOW:
                    ds[direction] = _new_dir_state()
                    continue
                pat = None
                for cand in prep["void15_by_idx"].get(i15, []):
                    # FVG 15M BARU: formasi setelah sentuhan (A-N2)
                    if cand["kind"] == kind and cand["form_i"] > d["touch_idx"]:
                        pat = cand
                        break
                if pat is None:
                    continue
                if use_h1:
                    ok, why = F.h1_agrees(prep, h1_i, direction)
                    if not ok:
                        if ts > accept_from_ts:
                            blocked.append(_blocked_narrow(
                                direction, ts, pat, why))
                        continue
                if direction == "long":
                    entry, sl = pat["hi"], d["swing_ext"]
                else:
                    entry, sl = pat["lo"], d["swing_ext"]
                risk = entry - sl if direction == "long" else sl - entry
                if risk <= 0:
                    if ts > accept_from_ts:
                        blocked.append(_blocked_narrow(
                            direction, ts, pat, "bad_risk"))
                    continue
                if ts > accept_from_ts:
                    events.append({
                        "direction": direction, "entry": entry, "sl": sl,
                        "tp": (entry + TP_R_NARROW * risk if direction == "long"
                               else entry - TP_R_NARROW * risk),
                        "risk": risk, "tp_r": TP_R_NARROW,
                        "pat_lo": pat["lo"], "pat_hi": pat["hi"],
                        "pat_form_ts": ts,
                        "touch_ts": c15[d["touch_idx"]]["ts"],
                        "fvg4h_lo": fvg["lo"], "fvg4h_hi": fvg["hi"],
                        "fvg4h_form_ts": prep["h4"][fvg["form_i"]]["ts"],
                        "signal_ts": ts,
                    })
                # opsi (b): reset ke idle setelah emit (lihat docstring modul)
                ds[direction] = _new_dir_state()
                continue
            # idle: deteksi sentuhan
            if fvg is None:
                continue
            if touch_event:
                d["phase"] = "touched"
                d["touch_idx"] = i15
                d["swing_ext"] = (candle["l"] if direction == "long"
                                  else candle["h"])
    return events, blocked


def _blocked_narrow(direction, ts, pat, reason):
    return {"direction": direction, "signal_ts": ts, "reason": reason,
            "pat_lo": pat["lo"], "pat_hi": pat["hi"], "pat_form_ts": ts}

# ------------------------------------------------------------------ broad arm
def replay_broad(prep, use_h1, frozen, accept_from_ts):
    """Replay state machine arm luas (post, pola OTE) di atas jendela 15M.
    Port setia run_broad + _broad_ote_step + _broad_try_pending di
    fvg_engine.py (pattern='ote') — kecuali: setelah pola di-emit, phase
    direset ke idle (bukan 'pending'); pelacakan fill/invalidasi pending
    adalah tugas ledger_update (lihat docstring modul).
    Mengembalikan (events, blocked): events = kandidat pending dengan
    pat_form_ts > accept_from_ts; blocked = pola yang terbentuk tapi tidak
    jadi trade (alasan: h1_blocked / bad_risk / no_tp_pool / tp_floor_skip)."""
    c15 = prep["c15"]
    events, blocked = [], []
    sw15 = prep["sw_15"]
    state = {"phase": "idle", "sweep": None, "swept_pending": False,
             "sweep_ref": None, "sweep_broken": False, "run": None,
             "last_hi": None, "last_lo": None,
             "prev_hi": None, "prev_lo": None, "sp15": 0, "bias": None}
    prev_bias = None
    for i15, candle in enumerate(c15):
        ts = candle["ts"]
        h4_i = prep["h4_idx"][i15]
        h1_i = prep["h1_idx"][i15]
        if _in_frozen(frozen, ts):
            state.update({"phase": "idle", "sweep": None,
                          "swept_pending": False, "sweep_ref": None,
                          "sweep_broken": False, "run": None})
            prev_bias = None
            continue
        # bias + pool ikut candle 4H (hanya berubah saat 4H baru close)
        bias = prep["bias4h"][h4_i] if h4_i >= 0 else None
        if prev_bias is not None and bias != prev_bias:
            if state["phase"] == "swept":
                state.update({"phase": "idle", "sweep": None,
                              "swept_pending": False, "run": None})
        prev_bias = bias
        state["bias"] = bias
        # majukan swing 15M terkonfirmasi (idx <= i15-2)
        while state["sp15"] < len(sw15) and sw15[state["sp15"]]["i"] <= i15 - 2:
            s = sw15[state["sp15"]]
            if s["kind"] == "high":
                state["prev_hi"], state["last_hi"] = (state["last_hi"],
                                                      s["price"])
            else:
                state["prev_lo"], state["last_lo"] = (state["last_lo"],
                                                      s["price"])
            state["sp15"] += 1
        direction = bias
        # diagnostik A-B3: close menembus swept level setelah sweep
        # (BUKAN invalidasi — hanya dicatat)
        if state["phase"] == "swept" and state["sweep"] is not None \
                and not state["sweep_broken"]:
            lvl = state["sweep"]["level"]
            if (direction == "long" and candle["c"] < lvl) \
                    or (direction == "short" and candle["c"] > lvl):
                state["sweep_broken"] = True
        if state["phase"] == "swept":
            if i15 > state["sweep"]["idx"] + PATTERN_WINDOW:
                state.update({"phase": "idle", "sweep": None, "run": None})
                continue
            made, ev, bl = _ote_step(prep, state, direction, candle, i15,
                                     ts, h4_i, h1_i, use_h1, accept_from_ts)
            if bl is not None:
                blocked.append(bl)
            if ev is not None:
                events.append(ev)
            if made:
                # opsi (b): reset ke idle setelah emit (lihat docstring modul)
                state.update({"phase": "idle", "sweep": None,
                              "swept_pending": False, "run": None,
                              "sweep_broken": False})
            continue
        # idle: deteksi sweep
        if direction is None:
            continue
        ref = state["last_lo"] if direction == "long" else state["last_hi"]
        if ref is None:
            continue
        if not state["swept_pending"]:
            if (direction == "long" and candle["l"] < ref) \
                    or (direction == "short" and candle["h"] > ref):
                state["swept_pending"] = True
                state["sweep_ref"] = ref
        if state["swept_pending"]:
            ref = state["sweep_ref"]
            if (direction == "long" and candle["c"] > ref) \
                    or (direction == "short" and candle["c"] < ref):
                # sweep terkonfirmasi -> cek level kunci (pool 4H)
                atr4 = prep["atr_h4"][h4_i] if h4_i >= 0 else None
                pools = (prep["pools_lo"][h4_i] if direction == "long"
                         else prep["pools_hi"][h4_i]) if h4_i >= 0 else []
                if atr4 is None:
                    state["swept_pending"] = False
                else:
                    near = any(abs(ref - pr) <= 0.5 * atr4 for pr in pools)
                    if near:
                        state["phase"] = "swept"
                        state["sweep"] = {"level": ref, "idx": i15,
                                          "dir": direction}
                        state["swept_pending"] = False
                        state["sweep_broken"] = False
                        state["run"] = None
                    else:
                        state["swept_pending"] = False
            elif (direction == "long" and candle["c"] < ref) \
                    or (direction == "short" and candle["c"] > ref):
                # breakdown: level jebol, bukan sweep
                state["swept_pending"] = False
    return events, blocked


def _ote_step(prep, st, direction, candle, i15, ts, h4_i, h1_i, use_h1,
              accept_from_ts):
    """Satu langkah pola OTE (port _broad_ote_step + _broad_try_pending).
    Mengembalikan (made, event_or_None, blocked_or_None)."""
    c15 = prep["c15"]
    prev_c = c15[i15 - 1]["c"] if i15 >= 1 else None
    if prev_c is None:
        return False, None, None
    if st["run"] is None:
        starts = (candle["c"] > prev_c) if direction == "long" \
            else (candle["c"] < prev_c)
        if not starts:
            return False, None, None
        st["run"] = {"start_idx": i15, "high": candle["h"],
                     "low": candle["l"]}
        return False, None, None
    st["run"]["high"] = max(st["run"]["high"], candle["h"])
    st["run"]["low"] = min(st["run"]["low"], candle["l"])
    ends = (candle["c"] <= prev_c) if direction == "long" \
        else (candle["c"] >= prev_c)
    if not ends:
        return False, None, None
    run_high, run_low = st["run"]["high"], st["run"]["low"]
    st["run"] = None
    lvl = st["sweep"]["level"]
    if direction == "long":
        leg = run_high - lvl
        if leg <= 0:
            return False, None, None
        zone_hi = run_high - 0.618 * leg
        zone_lo = run_high - 0.79 * leg
        entry, inv = zone_hi, zone_lo
    else:
        leg = lvl - run_low
        if leg <= 0:
            return False, None, None
        zone_lo = run_low + 0.618 * leg
        zone_hi = run_low + 0.79 * leg
        entry, inv = zone_lo, zone_hi
    # --- _broad_try_pending
    def _blocked(reason, extra=None):
        # blocked hanya dicatat untuk pola yang terbentuk sejak run terakhir
        # (pola lama sudah dicatat run sebelumnya — jangan ganda)
        if ts <= accept_from_ts:
            return None
        rec = {"direction": direction, "signal_ts": ts, "reason": reason,
               "pat_lo": zone_lo, "pat_hi": zone_hi, "pat_form_ts": ts}
        if extra:
            rec.update(extra)
        return rec

    if use_h1:
        ok, why = F.h1_agrees(prep, h1_i, direction)
        if not ok:
            return False, None, _blocked(why)
    if direction == "long":
        sl = lvl * (1 - SL_BUFFER)
        risk = entry - sl
    else:
        sl = lvl * (1 + SL_BUFFER)
        risk = sl - entry
    if risk <= 0:
        return False, None, _blocked("bad_risk")
    pools = prep["pools_hi"][h4_i] if direction == "long" \
        else prep["pools_lo"][h4_i]
    if direction == "long":
        cands = [pr for pr in pools if pr > entry]
        tp = min(cands) if cands else None
    else:
        cands = [pr for pr in pools if pr < entry]
        tp = max(cands) if cands else None
    if tp is None:
        return False, None, _blocked("no_tp_pool")
    tp_r = abs(tp - entry) / risk
    if tp_r < TP_FLOOR_R:
        return False, None, _blocked("tp_floor_skip",
                                     {"tp_r": round(tp_r, 3)})
    if ts <= accept_from_ts:
        return True, None, None
    return True, {
        "direction": direction, "entry": entry, "sl": sl, "tp": tp,
        "risk": risk, "tp_r": round(tp_r, 4),
        "pat_lo": zone_lo, "pat_hi": zone_hi, "pat_form_ts": ts,
        "sweep_level": lvl,
        "sweep_ts": c15[st["sweep"]["idx"]]["ts"],
        "sweep_broken": bool(st["sweep_broken"]),
        "signal_ts": ts,
    }, None


# ------------------------------------------------------------------ ledgers
def ledger_path(variant):
    return os.path.join(WORKDIR, LEDGER_FILES[variant])


def load_ledger(variant):
    p = ledger_path(variant)
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    cfg = VARIANTS[variant]
    return {"variant": variant, "arm": cfg["arm"],
            "pattern": cfg.get("pattern") or cfg.get("fvg_type"),
            "h1_filter": cfg["h1"], "method_id": cfg["method_id"],
            "method_slug": cfg["slug"],
            "fill_window_h": FILL_WINDOW_CANDLES * 0.25,
            "fill_window_candles_15m": FILL_WINDOW_CANDLES,
            "risk_pct_per_trade": RISK_PCT, "cap_max_open": CAP_MAX_OPEN,
            "universe": "fixed top-200-USDT snapshot 2026-11-27 09:09 WIB",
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
    """Equity hipotetis: equity *= (1 + outcome_R x 0,5%), berurutan close.
    (Port test2_engine.update_equity.)"""
    eq = led["equity"]
    eq["current"] = round(eq["current"] * (1 + outcome_R * RISK_PCT), 4)
    eq["peak"] = max(eq["peak"], eq["current"])
    if eq["peak"] > 0:
        eq["mdd_pct"] = round((eq["peak"] - eq["current"]) / eq["peak"] * 100, 2)
    closed = sorted([p for p in led["positions"] if p["status"] == "closed"
                     and p.get("close_ts")],
                    key=lambda p: p["close_ts"])
    cum, peak, mdd = 0.0, 0.0, 0.0
    for p in closed:
        cum += p.get("outcome_R") or 0
        peak = max(peak, cum)
        mdd = max(mdd, peak - cum)
    led["mdd_R_chrono"] = round(mdd, 2)


def paper_stats(led):
    closed = [p for p in led["positions"] if p["status"] == "closed"]
    wins = [p for p in closed if (p.get("outcome_R") or 0) > 0]
    total_r = sum(p.get("outcome_R") or 0 for p in closed)
    gross_win = sum(p["outcome_R"] for p in wins)
    gross_loss = sum(-p["outcome_R"] for p in closed
                     if (p.get("outcome_R") or 0) < 0)
    return {
        "total_positions": len(led["positions"]),
        "open": len([p for p in led["positions"] if p["status"] == "open"]),
        "pending": len([p for p in led["positions"]
                        if p["status"] == "pending_fill"]),
        "expired": len([p for p in led["positions"]
                        if p["status"] == "expired"]),
        "cancelled": len([p for p in led["positions"]
                          if p["status"] == "cancelled"]),
        "closed": len(closed),
        "wins": len(wins),
        "win_rate": round(len(wins) / len(closed) * 100, 1) if closed else None,
        "total_R": round(total_r, 2),
        "avg_R": round(total_r / len(closed), 3) if closed else None,
        "profit_factor": round(gross_win / gross_loss, 3)
        if gross_loss > 0 else None,
        "mdd_R_chrono": led.get("mdd_R_chrono", 0.0),
        "equity_current": led["equity"]["current"],
        "equity_mdd_pct": led["equity"]["mdd_pct"],
        "blocked_n": len(led.get("blocked", [])),
        "blocked_maxopen_n": len([b for b in led.get("blocked", [])
                                  if b["reason"] == "max-open"]),
    }


# ------------------------------------------------------------------ monitoring
def _cancel_position(led, p, reason, ts_ms, events, variant):
    p["status"] = "cancelled"
    p["close_ts"] = ts_ms
    p["close_time_wib"] = ts_to_wib(ts_ms) if ts_ms else None
    p["close_reason"] = reason
    p["outcome_R"] = 0.0
    events.append(f"[{variant}] PAPER CANCELLED ({reason}): {p['symbol']} "
                  f"{p['direction'].upper()} entry {p['entry']:.6g} "
                  f"({p['close_time_wib']} WIB)")


def _expire_position(led, p, ts_ms, events, variant):
    p["status"] = "expired"
    p["close_ts"] = ts_ms
    p["close_time_wib"] = ts_to_wib(ts_ms) if ts_ms else None
    p["close_reason"] = "expired"
    p["outcome_R"] = 0.0
    events.append(f"[{variant}] PAPER EXPIRED (no fill in 4h): {p['symbol']} "
                  f"{p['direction'].upper()} entry {p['entry']:.6g}")


def _fill_position(led, p, candle, events, variant):
    p["status"] = "open"
    p["fill_ts"] = candle["ts"]
    p["entry_ts"] = candle["ts"]
    p["fill_time_wib"] = ts_to_wib(candle["ts"])
    events.append(f"[{variant}] PAPER FILLED: {p['symbol']} "
                  f"{p['direction'].upper()} @ {p['entry']:.6g} "
                  f"({p['fill_time_wib']} WIB)")


def _close_position(led, p, candle, outcome, reason, events, variant):
    p["status"] = "closed"
    p["close_ts"] = candle["ts"]
    p["close_time_wib"] = ts_to_wib(candle["ts"])
    p["close_price"] = p["sl"] if reason == "sl" else (
        p["tp"] if reason == "tp" else candle["c"])
    p["outcome_R"] = outcome
    p["close_reason"] = "timeout_48h" if reason == "timeout" else reason
    update_equity(led, outcome)
    p["equity_after"] = led["equity"]["current"]
    events.append(f"[{variant}] PAPER CLOSED ({p['close_reason'].upper()}): "
                  f"{p['symbol']} {p['direction'].upper()} "
                  f"@ {p['close_price']:.6g} outcome {outcome:+.2f}R "
                  f"({p['close_time_wib']} WIB)")


def ledger_update(variant, led, prep_by_symbol, events, now_ms):
    """Monitoring fill/close/cancel semua posisi non-closed varian, memakai
    candle 15M yang SUDAH di-fetch run ini (tanpa fetch ulang).
    Urutan cek per candle pending (cermin fvg_engine): invalidasi anchor/
    bias -> invalidasi zona pola -> fill -> expiry (batas indeks candle).
    Posisi open: F.update_position (SL menang seri; timeout 48 jam)."""
    changed = False
    for p in led["positions"]:
        if p["status"] in ("closed", "expired", "cancelled"):
            continue
        prep = prep_by_symbol.get(p["symbol"])
        if prep is None:
            events.append(f"[{variant}] WARN {p['symbol']}: tanpa data 15M "
                          f"run ini, monitoring ditunda")
            continue
        c15 = prep["c15"]
        if p["status"] == "pending_fill":
            resolved = False
            for idx, c in enumerate(c15):
                if c["ts"] <= p["signal_ts"]:
                    continue
                h4_i = prep["h4_idx"][idx]
                if p["arm"] == "narrow":
                    # supersession: FVG 4H aktif berganti -> setup batal
                    act = (prep["active_void"][p["direction"]][h4_i]
                           if h4_i >= 0 else None)
                    if act is None or prep["h4"][act["form_i"]]["ts"] \
                            != p["fvg4h_form_ts"]:
                        _cancel_position(led, p, "fvg_superseded", c["ts"],
                                         events, variant)
                        changed, resolved = True, True
                        break
                    # invalidasi anchor: close 15M menembus ujung jauh FVG 4H
                    if (p["direction"] == "long"
                            and c["c"] < p["fvg4h_lo"]) \
                            or (p["direction"] == "short"
                                and c["c"] > p["fvg4h_hi"]):
                        _cancel_position(led, p, "anchor_invalidated",
                                         c["ts"], events, variant)
                        changed, resolved = True, True
                        break
                else:
                    # broad: bias 4H berbalik -> batal
                    bias = prep["bias4h"][h4_i] if h4_i >= 0 else None
                    if bias is not None and bias != p["direction"]:
                        _cancel_position(led, p, "bias_flipped", c["ts"],
                                         events, variant)
                        changed, resolved = True, True
                        break
                # invalidasi zona pola: close menembus tepi jauh zona
                if (p["direction"] == "long" and c["c"] < p["inv_level"]) \
                        or (p["direction"] == "short"
                            and c["c"] > p["inv_level"]):
                    _cancel_position(led, p, "invalidated", c["ts"],
                                     events, variant)
                    changed, resolved = True, True
                    break
                # fill: harga menyentuh entry limit
                if (p["direction"] == "long" and c["l"] <= p["entry"]) \
                        or (p["direction"] == "short"
                            and c["h"] >= p["entry"]):
                    _fill_position(led, p, c, events, variant)
                    changed, resolved = True, True
                    break
                # expiry: candle pertama di luar jendela 16 candle
                if c["ts"] > p["signal_ts"] + FILL_WINDOW_CANDLES * MS_15M:
                    _expire_position(led, p, c["ts"], events, variant)
                    changed, resolved = True, True
                    break
            if not resolved and now_ms - p["signal_ts"] \
                    > (FILL_WINDOW_CANDLES + 1) * MS_15M:
                # fallback waktu (fetch candle tertinggal): jendela habis
                _expire_position(led, p, None, events, variant)
                changed = True
        if p["status"] == "open":
            for c in c15:
                if c["ts"] <= p["fill_ts"]:
                    continue
                closed, outcome, reason = F.update_position(p, c, c["ts"])
                if closed:
                    _close_position(led, p, c, outcome, reason, events,
                                    variant)
                    changed = True
                    break
    if changed:
        save_ledger(variant, led)
    return led

# ------------------------------------------------------------------ state
def state_path():
    return os.path.join(WORKDIR, "signals_state_T25.json")


def load_state():
    p = state_path()
    if os.path.exists(p):
        with open(p) as f:
            return json.load(f)
    return {"last_15m_ts": None, "dedup": {}}


def save_state(state):
    with open(state_path(), "w") as f:
        json.dump(state, f, indent=1)


# ------------------------------------------------------------------ main scan
def _position_from_event(vid, sym, inst_id, ev):
    cfg = VARIANTS[vid]
    direction = ev["direction"]
    pid = f"{vid}-{sym}-{direction}-{ev['signal_ts']}"
    inv_level = ev["pat_lo"] if direction == "long" else ev["pat_hi"]
    return {
        "id": pid, "variant": vid, "arm": cfg["arm"],
        "pattern": cfg.get("pattern") or cfg.get("fvg_type"),
        "h1_filter": cfg["h1"],
        "symbol": sym, "instId": inst_id, "direction": direction,
        "entry": ev["entry"], "sl": ev["sl"], "tp": ev["tp"],
        "risk": ev["risk"],
        "risk_pct": ev["risk"] / ev["entry"] * 100.0 if ev["entry"] else 0.0,
        "tp_r": ev["tp_r"],
        "status": "pending_fill", "signal_ts": ev["signal_ts"],
        "signal_time_wib": ts_to_wib(ev["signal_ts"]),
        "pat_lo": ev["pat_lo"], "pat_hi": ev["pat_hi"],
        "pat_form_ts": ev["pat_form_ts"], "inv_level": inv_level,
        "sweep_level": ev.get("sweep_level"),
        "sweep_ts": ev.get("sweep_ts"),
        "sweep_broken": bool(ev.get("sweep_broken", False)),
        "fvg4h_lo": ev.get("fvg4h_lo"), "fvg4h_hi": ev.get("fvg4h_hi"),
        "fvg4h_form_ts": ev.get("fvg4h_form_ts"),
        "touch_ts": ev.get("touch_ts"),
        "sl_orig": ev["sl"], "touched_2r": False,
        "fill_ts": None, "fill_time_wib": None, "entry_ts": None,
        "close_ts": None, "close_time_wib": None, "close_price": None,
        "outcome_R": None, "close_reason": None, "equity_after": None,
    }


def _blocked_record(vid, sym, inst_id, ev, reason):
    return {"variant": vid, "symbol": sym, "instId": inst_id,
            "direction": ev["direction"], "signal_ts": ev["signal_ts"],
            "signal_time_wib": ts_to_wib(ev["signal_ts"]),
            "reason": reason, "entry": ev.get("entry"),
            "pat_lo": ev.get("pat_lo"), "pat_hi": ev.get("pat_hi"),
            "pat_form_ts": ev.get("pat_form_ts"),
            "blocked_at_wib": wib_now().strftime("%Y-%m-%d %H:%M")}


def run_scan(paper=True):
    """Satu run scan keempat varian T2-5. Returns run record dict."""
    now = wib_now()
    run_id = now.strftime("%Y%m%d-%H%M")
    log_prefix = "[t2-5]"
    print(f"{log_prefix} {now.strftime('%Y-%m-%d %H:%M WIB')} — scan T2-5 "
          f"({', '.join(VARIANTS)})")
    snap = T2.load_universe()
    symbols = [s["symbol"] for s in snap["symbols"]]
    state = load_state()
    last_ts = state.get("last_15m_ts")
    now_ms = int(time.time() * 1000)

    prep_by_symbol = {}
    fetch_errors = []
    last_closed_15m = None
    for sym in symbols:
        inst_id = f"{sym}-USDT-SWAP"
        try:
            c15 = T2.fetch_candles(inst_id, bar="15m", limit=300)
            h1 = T2.fetch_candles(inst_id, bar="1H", limit=100)
            h4 = T2.fetch_candles(inst_id, bar="4H", limit=200)
        except Exception as e:  # noqa: BLE001
            fetch_errors.append({"symbol": sym, "instId": inst_id,
                                 "error": str(e)})
            print(f"{log_prefix} WARN {inst_id}: fetch failed: {e}")
            continue
        if not c15:
            continue
        prep_by_symbol[sym] = prepare_symbol(h4, h1, c15)
        if last_closed_15m is None or c15[-1]["ts"] > last_closed_15m:
            last_closed_15m = c15[-1]["ts"]
        time.sleep(0.05)  # politeness: jaga rate limit OKX
    print(f"{log_prefix} universe fixed top-200 (snapshot "
          f"{snap['snapshot_time_wib'][:16]} WIB): {len(symbols)} simbol; "
          f"data OK {len(prep_by_symbol)} simbol; "
          f"fetch error {len(fetch_errors)}")
    if last_closed_15m is None:
        print(f"{log_prefix} ABORT: tidak ada data 15M sama sekali")
        return {"run_id": f"T25-{run_id}", "time_wib": now.isoformat(),
                "aborted": True, "fetch_errors": fetch_errors}
    if last_ts is None:
        # run pertama: hanya pola di candle 15M terakhir yang close
        # (tanpa backfill histori — konvensi Test #2)
        accept_from_ts = last_closed_15m - MS_15M
        print(f"{log_prefix} run pertama: hanya pola di candle 15M terakhir "
              f"({ts_to_wib(last_closed_15m)} WIB)")
    else:
        accept_from_ts = last_ts

    signals, blocked, events = [], [], []
    if paper:
        # Monitoring posisi LAMA dulu (sebelum replay): posisi yang close di
        # tengah jeda antar run (scan 1 jam) harus sudah punya close_ts saat
        # replay menghitung frozen intervals — kalau tidak, posisi itu
        # membekukan deteksi sampai "sekarang" dan pola yang terbentuk
        # setelah close di jam yang sama akan terlewat (beda vs scan 15 mnt).
        # ledger_update idempotent: posisi yang sudah resolved di-skip, yang
        # masih open/pending dicek ulang dari candle yang sama (hasil sama).
        for vid in VARIANTS:
            led = load_ledger(vid)
            ledger_update(vid, led, prep_by_symbol, events, now_ms)
    for sym in sorted(prep_by_symbol):
        prep = prep_by_symbol[sym]
        inst_id = f"{sym}-USDT-SWAP"
        for vid, cfg in VARIANTS.items():
            led = load_ledger(vid)
            frozen = _frozen_intervals(led, sym)
            if cfg["arm"] == "narrow":
                evs, bls = replay_narrow(prep, cfg["h1"], frozen,
                                         accept_from_ts)
            else:
                evs, bls = replay_broad(prep, cfg["h1"], frozen,
                                        accept_from_ts)
            for b in bls:
                rec = _blocked_record(vid, sym, inst_id, b, b["reason"])
                if not any(x["symbol"] == rec["symbol"]
                           and x["signal_ts"] == rec["signal_ts"]
                           and x["reason"] == rec["reason"]
                           for x in led["blocked"]):
                    led["blocked"].append(rec)
                    blocked.append(rec)
            for ev in evs:
                ev = {**ev, "variant": vid, "symbol": sym,
                      "instId": inst_id}
                signals.append(ev)
            if bls:
                save_ledger(vid, led)

    accepted = []
    if paper:
        for ev in sorted(signals, key=lambda s: s["signal_ts"]):
            vid = ev["variant"]
            led = load_ledger(vid)
            pos = _position_from_event(vid, ev["symbol"], ev["instId"], ev)
            if any(p["id"] == pos["id"] for p in led["positions"]):
                continue
            dkey = (f"{vid}:{ev['symbol']}:{ev['direction']}:"
                    f"{ev['signal_ts']}")
            if dkey in state.get("dedup", {}):
                continue
            # satu posisi terbuka per simbol per varian
            if any(p["symbol"] == ev["symbol"]
                   and p["status"] in ("open", "pending_fill")
                   for p in led["positions"]):
                led["blocked"].append(_blocked_record(
                    vid, ev["symbol"], ev["instId"], ev,
                    "symbol-already-open"))
                save_ledger(vid, led)
                blocked.append(led["blocked"][-1])
                continue
            # cap max-open SEBELUM fill
            if open_count(led) >= CAP_MAX_OPEN:
                led["blocked"].append(_blocked_record(
                    vid, ev["symbol"], ev["instId"], ev, "max-open"))
                save_ledger(vid, led)
                blocked.append(led["blocked"][-1])
                events.append(f"[{vid}] BLOCKED max-open (cap {CAP_MAX_OPEN}): "
                              f"{ev['symbol']} {ev['direction'].upper()} "
                              f"entry {ev['entry']:.6g}")
                continue
            led["positions"].append(pos)
            save_ledger(vid, led)
            state.setdefault("dedup", {})[dkey] = now_ms
            accepted.append(ev)
            events.append(f"[{vid}] PAPER OPEN (pending fill): {ev['symbol']} "
                          f"{ev['direction'].upper()} entry {ev['entry']:.6g} "
                          f"SL {ev['sl']:.6g} TP {ev['tp']:.6g} "
                          f"(TP {ev['tp_r']}R, signal "
                          f"{ts_to_wib(ev['signal_ts'])} WIB)")
        # majukan state SETELAH posisi tercatat (bila run crash sebelum ini,
        # run berikut memproses ulang candle yang sama — cek id cegah ganda)
        state["last_15m_ts"] = last_closed_15m
        save_state(state)
        # monitoring lagi (pass ke-2): posisi BARU yang dibuat run ini ikut
        # dicek fill-nya di run yang sama, seperti sebelumnya; posisi lama
        # sudah ditangani pass ke-1 di atas (idempotent, tidak ganda).
        for vid in VARIANTS:
            led = load_ledger(vid)
            ledger_update(vid, led, prep_by_symbol, events, now_ms)

    run = {"run_id": f"T25-{run_id}", "time_wib": now.isoformat(),
           "variants": list(VARIANTS),
           "universe": "fixed top-200-USDT snapshot "
                       f"{snap['snapshot_time_wib'][:16]} WIB",
           "data_source": "OKX USDT-SWAP (public)",
           "symbols_n": len(symbols), "checked_n": len(prep_by_symbol),
           "fetch_errors": fetch_errors,
           "signals_n": len(signals), "accepted_n": len(accepted),
           "blocked_n": len(blocked),
           "signals": signals, "blocked": blocked, "events": events}
    os.makedirs(RUNS, exist_ok=True)
    with open(os.path.join(RUNS, f"T25-{run_id}.json"), "w") as f:
        json.dump(run, f, indent=1)
    _write_md_logs(now, signals, blocked, events, fetch_errors)
    print(f"{log_prefix} DONE: {len(accepted)} posisi baru / {len(signals)} "
          f"sinyal dari {len(prep_by_symbol)} simbol dicek; {len(blocked)} "
          f"diblokir; {len(fetch_errors)} fetch error")
    return run


def _write_md_logs(now, signals, blocked, events, fetch_errors):
    md = [f"# T2-5 signals — {now.strftime('%Y-%m-%d %H:%M WIB')}",
          "",
          f"Universe: fixed top-200-USDT. Sinyal baru: {len(signals)}. "
          f"Diblokir: {len(blocked)}. Fetch error: {len(fetch_errors)}.",
          ""]
    for s in signals:
        md += [f"## [{s['variant']}] {s['symbol']} — "
               f"{s['direction'].upper()}",
               f"- Entry (limit): **{s['entry']:.6g}** | SL: **{s['sl']:.6g}** "
               f"| TP: **{s['tp']:.6g}** ({s['tp_r']}R) | "
               f"risk {s['risk'] / s['entry'] * 100:.2f}%",
               f"- Sinyal: pola 15M {ts_to_wib(s['signal_ts'])} WIB",
               ""]
    if not signals:
        md.append("Tidak ada sinyal baru pada run ini.")
    with open(os.path.join(WORKDIR,
                           f"signals-T25-{now.strftime('%Y-%m-%d')}.md"),
              "a") as f:
        f.write("\n".join(md) + "\n")

    log = os.path.join(WORKDIR, f"paper-log-T25-{now.strftime('%Y-%m-%d')}.md")
    with open(log, "a") as f:
        f.write(f"\n## Run {now.strftime('%H:%M WIB')}\n")
        for e in events:
            f.write(f"- {e}\n")
        if not events:
            f.write("- Tidak ada event paper baru.\n")
        for vid in VARIANTS:
            st = paper_stats(load_ledger(vid))
            f.write(f"- [{vid}] total {st['total_positions']} posisi | open "
                    f"{st['open']} | pending {st['pending']} | closed "
                    f"{st['closed']} | win rate "
                    f"{st['win_rate'] if st['win_rate'] is not None else '-'}% | "
                    f"total {st['total_R']}R | avg {st['avg_R']}R | "
                    f"equity {st['equity_current']} | blocked "
                    f"{st['blocked_n']} (max-open {st['blocked_maxopen_n']})\n")


if __name__ == "__main__":
    import t2_5_selfcheck
    n_ok, n_total = t2_5_selfcheck.run_all()
    print(f"[t2-5 self-check] {n_ok}/{n_total} lolos")
    sys.exit(0 if n_ok == n_total else 1)
