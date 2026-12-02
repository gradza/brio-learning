#!/usr/bin/env python3
"""Backtest CRT — Candle Range Theory (RESEARCH ONLY).

Spec (otoritas utama): brief parent 29 Nov 2026 14:32 WIB + STUDY.md
(~/workspace/brio-belajar/trading-kripto/crt/STUDY.md).
6 kombinasi, 15 simbol Binance, walk-forward IS 2024 / OOS Jan-Okt 2025,
fee 0,04% dilaporkan terpisah (tidak dipotong dari outcome_R).

Data: Binance UM klines, dipakai ulang dari own-method-v3/engine_v3
(monthly zips, data/klines/). Stdlib only. No API keys, no trading.

Konvensi anti-lookahead: semua keputusan hanya memakai candle yang SUDAH
close. Setup CRT diputuskan saat C2 close; entry dicari di candle-candle
LTF SETELAH candle pembentuk sinyal (CHoCH/FVG diketahui saat close
candle itu); fill hanya pada candle-candle setelah pending dibuat.
SL menang atas TP bila keduanya kena pada candle yang sama (konservatif,
konvensi v3/T2-5). Fill limit dimodelkan pada harga limit.

Tafsir tambahan (semua didokumentasikan di REPORT.md § Asumsi):
  A-C1  CHoCH = close LTF menembus swing high/low terakhir yang
        terkonfirmasi (fractal-5, indeks <= k-2) — definisi harfiah brief,
        TANPA syarat lower-low/higher-high, hammer/engulfing, atau volume
        seperti own_rules.choch_and_reversal.
  A-C2  Swing yang ditembus harus terbentuk selama C2 atau C3 (indeks
        swing >= indeks LTF pertama C2) — level basi dari sebelum C2
        tidak dihitung.
  A-C3  FVG entry harus terbentuk SETELAH C2 close (form_i di dalam
        jendela C3) dan belum terisi penuh saat pending dibuat; dipakai
        FVG terbaru yang memenuhi syarat.
  A-C4  Timestamp fill/exit = close-time candle tempat kejadian
        (ts + tf_ms). Periode IS/OOS memakai entry_ts (fill).
  A-C5  Cancelled (wick C2 tertembus sebelum fill) secara struktural
        ~tidak mungkin terjadi: level entry selalu berada di antara harga
        dan ekstrem wick, jadi candle yang menembus wick pasti menyentuh
        entry dulu -> fill + SL pada candle yang sama (-1R), bukan 0R.
        Cek cancel tetap diimplementasikan (di cabang "belum ter-fill").
  A-C6  Satu posisi per simbol per kombinasi; setup yang C2-nya close
        saat posisi masih terbuka di-skip. Tidak ada cap max-open
        (brief tidak menyebutkannya; sinyal CRT jarang).
  A-C7  Timeout 48 jam dicek pada close candle: bila candle yang
        close-nya >= entry_ts + 48 jam tidak kena TP/SL, tutup di harga
        close candle itu (force close).
"""
import bisect
import json
import math
import os
import sys
from collections import Counter, defaultdict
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
MS_1D = 86400000
TIMEOUT_MS = 48 * 3600000
SL_BUFFER = 0.0025        # 0,25% di luar ekstrem wick C2 (konvensi Test #2)
MIN_SWEEP_ATR = 0.05      # sweep minimum 0,05 x ATR(HTF,14)
SWEEP_CAP = 0.40          # CRT-6: skip bila sweep > 40% range C1
RISK_PCT = 0.5
DAYS_IS = 366             # 2024 kabisat
DAYS_OOS = 304            # Jan-Okt 2025
TOP10_MC = {"BTC", "ETH", "XRP", "SOL", "DOGE",
            "ADA", "LINK", "AVAX", "LTC", "DOT"}

COMBOS = [
    {"tag": "CRT-1", "desc": "base 4H/15M, entry FVG, TP ujung C1",
     "tf": "4h", "entry": "fvg", "tp": "far", "pd": False, "sweep_cap": False},
    {"tag": "CRT-2", "desc": "base + filter premium/discount",
     "tf": "4h", "entry": "fvg", "tp": "far", "pd": True, "sweep_cap": False},
    {"tag": "CRT-3", "desc": "base, TP midpoint/EQ 50% C1",
     "tf": "4h", "entry": "fvg", "tp": "eq", "pd": False, "sweep_cap": False},
    {"tag": "CRT-4", "desc": "entry agresif retest level sweep",
     "tf": "4h", "entry": "retest", "tp": "far", "pd": False, "sweep_cap": False},
    {"tag": "CRT-5", "desc": "C1 daily, entry 1H (CHoCH+FVG), TP ujung",
     "tf": "1d", "entry": "fvg", "tp": "far", "pd": False, "sweep_cap": False},
    {"tag": "CRT-6", "desc": "base + skip sweep > 40% range C1",
     "tf": "4h", "entry": "fvg", "tp": "far", "pd": False, "sweep_cap": True},
]


# ------------------------------------------------------------------ helpers
def _last_swing_arrays(candles, swings):
    """Per indeks: swing high/low terakhir yang TERKONFIRMASI
    (indeks swing <= i-2) — harga + indeks swing-nya."""
    n = len(candles)
    hi_p = [None] * n
    hi_i = [None] * n
    lo_p = [None] * n
    lo_i = [None] * n
    his = [s for s in swings if s["kind"] == "high"]
    los = [s for s in swings if s["kind"] == "low"]
    hp = lp = 0
    cur_hi = cur_lo = None
    cur_hi_i = cur_lo_i = None
    for i in range(n):
        while hp < len(his) and his[hp]["i"] <= i - 2:
            cur_hi, cur_hi_i = his[hp]["price"], his[hp]["i"]
            hp += 1
        while lp < len(los) and los[lp]["i"] <= i - 2:
            cur_lo, cur_lo_i = los[lp]["price"], los[lp]["i"]
            lp += 1
        hi_p[i], hi_i[i] = cur_hi, cur_hi_i
        lo_p[i], lo_i[i] = cur_lo, cur_lo_i
    return hi_p, hi_i, lo_p, lo_i


def _window(ts_list, start_ts, end_ts):
    """Indeks [i0, i1] candle dengan ts dalam [start_ts, end_ts)."""
    i0 = bisect.bisect_left(ts_list, start_ts)
    i1 = bisect.bisect_left(ts_list, end_ts) - 1
    return i0, i1


def load_all():
    """Muat klines + precompute per simbol. Mengembalikan (pre, missing)."""
    pre, missing_all = {}, []
    for sym in SYMBOLS:
        d = {}
        for iv in ("1d", "4h", "1h", "15m"):
            d[iv], miss = B.load_series(sym, iv)
            missing_all += miss
        h4, c15, h1, d1 = d["4h"], d["15m"], d["1h"], d["1d"]
        sw15 = R.swing_fractals(c15)
        sw1h = R.swing_fractals(h1)
        fvg15 = R.find_fvgs(c15)
        fvg1h = R.find_fvgs(h1)
        pre[sym] = {
            "d1": d1, "h4": h4, "h1": h1, "c15": c15,
            "d1_ts": [c["ts"] for c in d1],
            "h4_ts": [c["ts"] for c in h4],
            "h1_ts": [c["ts"] for c in h1],
            "c15_ts": [c["ts"] for c in c15],
            "atr_h4": R.atr(h4, 14),
            "atr_d1": R.atr(d1, 14),
            "sw15": _last_swing_arrays(c15, sw15),
            "sw1h": _last_swing_arrays(h1, sw1h),
            "fvg15_by_form": {f["i"]: f for f in fvg15},
            "fvg1h_by_form": {f["i"]: f for f in fvg1h},
        }
        print(f"  {sym}: 1d={len(d1)} 4h={len(h4)} 1h={len(h1)} "
              f"15m={len(c15)}", flush=True)
    return pre, missing_all


# ------------------------------------------------------------------ sweep stats
def sweep_diagnostics(pre):
    """Klasifikasi C2 untuk SETIAP candle C1 kandidat di window (4H dan
    daily). Combo-independent: berapa % sweep berakhir breakout vs CRT."""
    out = {}
    for tf, htf_key, atr_key, ms in (("4h", "h4", "atr_h4", MS_4H),
                                     ("1d", "d1", "atr_d1", MS_1D)):
        cnt = Counter()
        depths = []
        for sym in SYMBOLS:
            p = pre[sym]
            htf = p[htf_key]
            atr = p[atr_key]
            for j in range(len(htf) - 1):
                c1, c2 = htf[j], htf[j + 1]
                if c1["ts"] < WINDOW_START.timestamp() * 1000:
                    continue
                if c1["ts"] >= WINDOW_END.timestamp() * 1000:
                    continue
                a = atr[j + 1]
                if a is None:
                    continue
                rng = c1["h"] - c1["l"]
                if rng <= 0:
                    cnt["no_range"] += 1
                    continue
                s_lo = c1["l"] - c2["l"]
                s_hi = c2["h"] - c1["h"]
                cnt["c1_candidates"] += 1
                if s_lo > 0 and s_hi > 0:
                    cnt["sweep_both_sides"] += 1
                    continue
                if s_lo <= 0 and s_hi <= 0:
                    cnt["inside_bar"] += 1
                    continue
                depth = s_lo if s_lo > 0 else s_hi
                if not (c2["c"] < c1["h"] and c2["c"] > c1["l"]):
                    cnt["sweep_breakout_close_outside"] += 1
                    continue
                if depth < MIN_SWEEP_ATR * a:
                    cnt["sweep_too_shallow"] += 1
                    continue
                cnt["crt_valid"] += 1
                depths.append(round(depth / rng * 100, 2))
        depths_s = sorted(depths)
        def _pct(q):
            if not depths_s:
                return None
            return depths_s[min(len(depths_s) - 1, max(0, int(q * len(depths_s))))]
        swept = cnt["crt_valid"] + cnt["sweep_breakout_close_outside"]
        out[tf] = {
            "counts": dict(cnt),
            "swept_one_side_total": swept,
            "pct_crt_of_swept": (round(100.0 * cnt["crt_valid"] / swept, 1)
                                 if swept else None),
            "pct_breakout_of_swept": (round(
                100.0 * cnt["sweep_breakout_close_outside"] / swept, 1)
                if swept else None),
            "sweep_depth_pct_of_range": {
                "n": len(depths_s), "median": _pct(0.5),
                "p10": _pct(0.1), "p90": _pct(0.9),
                "buckets": {
                    "0-10%": sum(1 for x in depths_s if x < 10),
                    "10-20%": sum(1 for x in depths_s if 10 <= x < 20),
                    "20-30%": sum(1 for x in depths_s if 20 <= x < 30),
                    "30-40%": sum(1 for x in depths_s if 30 <= x < 40),
                    ">40%": sum(1 for x in depths_s if x >= 40),
                },
            },
        }
    return out


# ------------------------------------------------------------------ one combo
def run_combo(pre, combo):
    tf = combo["tf"]
    if tf == "4h":
        htf_key, atr_key, ms_htf = "h4", "atr_h4", MS_4H
        ltf_key, ms_ltf = "c15", MS_15M
        sw_key, fvg_key = "sw15", "fvg15_by_form"
    else:
        htf_key, atr_key, ms_htf = "d1", "atr_d1", MS_1D
        ltf_key, ms_ltf = "h1", MS_1H
        sw_key, fvg_key = "sw1h", "fvg1h_by_form"

    trades = []
    diag = Counter()
    open_left = 0
    entries = {"IS": 0, "OOS": 0}

    for sym in SYMBOLS:
        p = pre[sym]
        htf = p[htf_key]
        atr = p[atr_key]
        ltf = p[ltf_key]
        ltf_ts = p[ltf_key + "_ts"]
        hi_p, hi_i, lo_p, lo_i = p[sw_key]
        fvg_by_form = p[fvg_key]
        blocked_until = -1  # exit_ts posisi terbuka terakhir (ms)

        for j in range(len(htf) - 2):
            c1, c2, c3 = htf[j], htf[j + 1], htf[j + 2]
            if c1["ts"] < WINDOW_START.timestamp() * 1000:
                continue
            if c1["ts"] >= WINDOW_END.timestamp() * 1000:
                continue
            c2_close_ts = c2["ts"] + ms_htf
            if c2_close_ts <= blocked_until:
                diag["skipped_position_open"] += 1
                continue
            a = atr[j + 1]
            if a is None:
                continue
            rng = c1["h"] - c1["l"]
            if rng <= 0:
                continue
            s_lo = c1["l"] - c2["l"]
            s_hi = c2["h"] - c1["h"]
            if (s_lo > 0) == (s_hi > 0):
                continue  # inside bar atau kedua sisi tersapu
            if not (c2["c"] < c1["h"] and c2["c"] > c1["l"]):
                continue  # breakout, bukan CRT
            depth = s_lo if s_lo > 0 else s_hi
            if depth < MIN_SWEEP_ATR * a:
                continue
            direction = "long" if s_lo > 0 else "short"
            eq = (c1["h"] + c1["l"]) / 2.0
            if combo["sweep_cap"] and depth > SWEEP_CAP * rng:
                diag["sweep_cap_skip"] += 1
                continue
            if combo["pd"]:
                if direction == "long" and not (c2["c"] < eq):
                    diag["pd_filter_skip"] += 1
                    continue
                if direction == "short" and not (c2["c"] > eq):
                    diag["pd_filter_skip"] += 1
                    continue
            diag["crt_setups"] += 1
            wick = c2["l"] if direction == "long" else c2["h"]
            sl = (wick * (1 - SL_BUFFER) if direction == "long"
                  else wick * (1 + SL_BUFFER))
            tp = ((c1["h"] if direction == "long" else c1["l"])
                  if combo["tp"] == "far" else eq)

            # ---- jendela entry: candle-candle LTF di dalam C3
            k0, k1 = _window(ltf_ts, c3["ts"], c3["ts"] + ms_htf)
            if k1 < k0:
                diag["no_ltf_candles"] += 1
                continue
            c2_first_ltf = bisect.bisect_left(ltf_ts, c2["ts"])

            pending = None
            if combo["entry"] == "retest":
                # CRT-4: limit di level yang di-sweep, langsung saat C2 close.
                entry = c1["l"] if direction == "long" else c1["h"]
                pending = {"entry": entry, "from_k": k0, "kind": "retest"}
            else:
                # CRT-1/2/3/5/6: tunggu CHoCH + FVG pada leg displacement.
                choch = False
                for k in range(k0, k1 + 1):
                    if not choch:
                        if direction == "long":
                            if (hi_i[k] is not None
                                    and hi_i[k] >= c2_first_ltf
                                    and ltf[k]["c"] > hi_p[k]):
                                choch = True
                        else:
                            if (lo_i[k] is not None
                                    and lo_i[k] >= c2_first_ltf
                                    and ltf[k]["c"] < lo_p[k]):
                                choch = True
                    if choch:
                        fvg = None
                        want = "bull" if direction == "long" else "bear"
                        for fi in range(k, k0 - 1, -1):
                            cand = fvg_by_form.get(fi)
                            if cand is None or cand["kind"] != want:
                                continue
                            if not R.fvg_unfilled(cand, ltf, k):
                                continue
                            fvg = cand
                            break
                        if fvg is not None:
                            entry = (fvg["hi"] if direction == "long"
                                     else fvg["lo"])
                            pending = {"entry": entry, "from_k": k + 1,
                                       "kind": "fvg", "fvg_form_i": fvg["i"],
                                       "fvg_lo": fvg["lo"], "fvg_hi": fvg["hi"]}
                            break
                if pending is None:
                    diag["no_choch_fvg_in_c3"] += 1
                    continue

            risk = abs(pending["entry"] - sl)
            if risk <= 0:
                diag["bad_risk"] += 1
                continue
            if direction == "long" and pending["entry"] >= tp:
                diag["entry_beyond_tp"] += 1
                continue
            if direction == "short" and pending["entry"] <= tp:
                diag["entry_beyond_tp"] += 1
                continue
            tp_r = abs(tp - pending["entry"]) / risk
            diag["pending_created"] += 1

            # ---- fill dalam jendela C3
            filled_m = None
            cancelled = False
            for m in range(pending["from_k"], k1 + 1):
                c = ltf[m]
                touched = (c["l"] <= pending["entry"] if direction == "long"
                           else c["h"] >= pending["entry"])
                if touched:
                    filled_m = m
                    break
                if ((direction == "long" and c["l"] < wick)
                        or (direction == "short" and c["h"] > wick)):
                    cancelled = True
                    break
            if cancelled:
                diag["cancelled"] += 1
                continue
            if filled_m is None:
                diag["expired"] += 1
                continue
            diag["filled"] += 1
            entry = pending["entry"]
            entry_ts = ltf[filled_m]["ts"] + ms_ltf  # A-C4: close-time
            period = ("IS" if entry_ts < IS_END.timestamp() * 1000
                      else "OOS")
            entries[period] += 1

            # ---- kelola posisi pada candle LTF sejak candle fill
            outcome = None
            reason = None
            exit_ts = None
            exit_price = None
            for m in range(filled_m, len(ltf)):
                c = ltf[m]
                hit_sl = (c["l"] <= sl if direction == "long"
                          else c["h"] >= sl)
                hit_tp = (c["h"] >= tp if direction == "long"
                          else c["l"] <= tp)
                close_ts = c["ts"] + ms_ltf
                if hit_sl:
                    outcome, reason = -1.0, "sl"
                    exit_ts, exit_price = close_ts, sl
                    break
                if hit_tp:
                    outcome, reason = tp_r, "tp"
                    exit_ts, exit_price = close_ts, tp
                    break
                if close_ts >= entry_ts + TIMEOUT_MS:
                    outcome = ((c["c"] - entry) / risk if direction == "long"
                               else (entry - c["c"]) / risk)
                    reason = "timeout_48h"
                    exit_ts, exit_price = close_ts, c["c"]
                    break
            if outcome is None:
                open_left += 1
                blocked_until = 10 ** 18
                continue
            blocked_until = exit_ts
            trades.append({
                "symbol": sym, "combo": combo["tag"],
                "direction": direction, "entry": entry, "sl": sl, "tp": tp,
                "risk": risk, "tp_r": round(tp_r, 3),
                "c1_ts": c1["ts"], "c2_ts": c2["ts"], "c3_ts": c3["ts"],
                "entry_ts": entry_ts, "exit_ts": exit_ts,
                "exit_price": exit_price, "outcome_R": round(outcome, 4),
                "reason": reason,
                "hold_hours": round((exit_ts - entry_ts) / 3600000, 2),
                "period": period,
                "sweep_depth_pct_range": round(depth / rng * 100, 2),
                "entry_kind": pending["kind"],
            })
    return {"trades": trades, "entries": entries, "open_left": open_left,
            "diagnostics": dict(diag)}
