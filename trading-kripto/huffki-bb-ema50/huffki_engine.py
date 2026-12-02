#!/usr/bin/env python3
"""Backtest metode HuffKi24015 — "Bollinger Band x EMA50" (RESEARCH ONLY).

Spec (otoritas utama): STUDY.md di folder ini (28 Nov 2026).
  Entry LONG: candle close dengan BODY di atas +2sigma (close > upper)
  DAN close > EMA50 -> entry di close candle itu. SHORT mirror.
  Exit: candle berlawanan arah yang close-nya kembali ke dalam band
  (long: close < upper; short: close > lower) -> close di close candle itu.
  Timeout 48 jam dari entry (close di harga pasar).
  SL: penulis TIDAK menyebut SL -> 3 varian diuji (EMA50 / breakout-candle /
  mid-BB). Squeeze: 2 varian (OFF / ON).

6 kombinasi: S0-SLema, S0-SLbrk, S0-SLmid, S1-SLema, S1-SLbrk, S1-SLmid.

Data: Binance spot klines 30m (data.binance.vision, monthly zips) untuk
15 simbol kripto; XAUT dari OKX spot history-candles API (Binance TIDAK
punya histori XAUTUSDT 2024-2025 — candle pertama 2026-03-26).
Walk-forward IS 2024 / OOS Jan-Okt 2025, fee 0,04% dilaporkan terpisah.
Stdlib only. No API keys, no trading.

Konvensi anti-lookahead: backtest dievaluasi per candle 30m yang SUDAH
close. Semua indikator (BB20, EMA50, bandwidth) dihitung dari close yang
sudah diketahui pada candle itu. Entry hanya dari close candle breakout;
SL/exit hanya dievaluasi pada candle-candle SETELAH entry. SL menang atas
exit bila keduanya kena pada candle yang sama (konservatif, konvensi v3).
"""
import bisect
import csv
import io
import json
import math
import os
import sys
import zipfile
from collections import Counter, deque
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE_V3 = os.path.abspath(os.path.join(
    HERE, "..", "own-method-v3", "engine_v3"))
sys.path.insert(0, ENGINE_V3)
import backtest as B

SYMBOLS = B.SYMBOLS + ["XAUT"]
DATA_ZIPS = os.path.join(HERE, "data", "klines")
DATA_XAUT_CSV = os.path.join(HERE, "data", "XAUT-USDT-30m.csv")
WINDOW_START = B.WINDOW_START
IS_END = B.IS_END
WINDOW_END = B.WINDOW_END
MS_30M = 1800000
TIMEOUT_CANDLES = 96            # 48 jam / 30 menit
BB_PERIOD = 20                  # ASUMSI (penulis tidak menyebut periode)
BB_DEV = 2.0
EMA_PERIOD = 50
SQUEEZE_PCT = 0.20              # bandwidth di bawah persentil-20
SQUEEZE_LOOKBACK = 100          # dari 100 candle terakhir
SQUEEZE_WINDOW = 48             # dalam 24 jam (48 x 30m) sebelum breakout
RISK_PCT = 0.5
DAYS_IS = 366
DAYS_OOS = 304

# ------------------------------------------------------------------ data
def load_series_spot(sym):
    """Muat klines 30m spot Binance (monthly zips, Des 2023-Okt 2025)."""
    months = [(2023, 12)] + [(2024, m) for m in range(1, 13)] \
        + [(2025, m) for m in range(1, 11)]
    candles, missing = [], []
    for (y, m) in months:
        path = os.path.join(DATA_ZIPS, f"{sym}USDT-30m-{y}-{m:02d}.zip")
        if not os.path.exists(path):
            missing.append(f"{sym}-30m-{y}-{m:02d}")
            continue
        with zipfile.ZipFile(path) as z:
            text = z.read(z.namelist()[0]).decode()
        for row in csv.reader(io.StringIO(text)):
            if not row or not row[0].isdigit():
                continue
            ts = int(row[0])
            # Zip spot 30m 2025 memakai timestamp MIKRODETIK (bukan ms):
            # normalisasi ke ms. (Ditemukan 28 Nov 2026: 14.592 baris 2025.)
            if ts > 10**14:
                ts //= 1000
            candles.append({"ts": ts, "o": float(row[1]),
                            "h": float(row[2]), "l": float(row[3]),
                            "c": float(row[4]), "v": float(row[5])})
    candles.sort(key=lambda c: c["ts"])
    out, seen = [], set()
    for c in candles:
        if c["ts"] not in seen:
            seen.add(c["ts"])
            out.append(c)
    return out, missing


def load_series_xaut():
    """Muat klines 30m XAUT-USDT spot OKX (CSV dari fetch_xaut_okx.py)."""
    candles = []
    with open(DATA_XAUT_CSV, newline="") as f:
        for row in csv.DictReader(f):
            candles.append({"ts": int(row["ts"]), "o": float(row["o"]),
                            "h": float(row["h"]), "l": float(row["l"]),
                            "c": float(row["c"]), "v": float(row["v"])})
    candles.sort(key=lambda c: c["ts"])
    return candles


def load_all():
    data, missing = {}, {}
    for sym in B.SYMBOLS:
        data[sym], missing[sym] = load_series_spot(sym)
    data["XAUT"] = load_series_xaut()
    missing["XAUT"] = []
    return data, missing

# -------------------------------------------------------------- indicators
def compute_indicators(candles):
    """BB(20, 2sigma, std populasi), EMA50, bandwidth, flag squeeze-24h.
    Mengembalikan list dict per candle (hanya candle dengan indikator
    lengkap yang terisi; indeks selaras dengan `candles`).
    Squeeze flag (A-H3): True bila ada candle j dalam 48 candle SEBELUM i
    yang bandwidth-nya di bawah persentil-20 dari 100 bandwidth sebelum j.
    """
    n = len(candles)
    closes = [c["c"] for c in candles]
    mid = [None] * n
    upper = [None] * n
    lower = [None] * n
    bw = [None] * n
    ema = [None] * n
    # --- EMA50 (seed SMA50)
    k = 2.0 / (EMA_PERIOD + 1)
    s = sum(closes[:EMA_PERIOD])
    ema[EMA_PERIOD - 1] = s / EMA_PERIOD
    for i in range(EMA_PERIOD, n):
        ema[i] = k * closes[i] + (1 - k) * ema[i - 1]
    # --- BB20 rolling (sum & sumsq window)
    wsum = 0.0
    wss = 0.0
    win = deque()
    for i, c in enumerate(closes):
        win.append(c)
        wsum += c
        wss += c * c
        if len(win) > BB_PERIOD:
            old = win.popleft()
            wsum -= old
            wss -= old * old
        if len(win) == BB_PERIOD:
            mean = wsum / BB_PERIOD
            var = max(wss / BB_PERIOD - mean * mean, 0.0)
            sd = math.sqrt(var)
            mid[i] = mean
            upper[i] = mean + BB_DEV * sd
            lower[i] = mean - BB_DEV * sd
            bw[i] = (upper[i] - lower[i]) / mean if mean else None
    # --- squeeze flag: bandwidth percentile (trailing 100, eksklusif)
    # sorted window of prior-100 bandwidths, geser per candle.
    sq = [False] * n
    sorted_bw = []
    for i in range(n):
        if bw[i] is None:
            continue
        # percentile bw[i] terhadap 100 bw sebelumnya (i-100..i-1)
        if len(sorted_bw) >= 20:
            rank = bisect.bisect_left(sorted_bw, bw[i])
            pct = rank / len(sorted_bw)
            if pct < SQUEEZE_PCT:
                sq[i] = True
        bisect.insort(sorted_bw, bw[i])
        if len(sorted_bw) > SQUEEZE_LOOKBACK:
            old = bw[i - SQUEEZE_LOOKBACK]
            j = bisect.bisect_left(sorted_bw, old)
            del sorted_bw[j]
    # flag squeeze-24h: ada sq[j] True untuk j dalam [i-48, i-1]
    sq24 = [False] * n
    run = 0
    for i in range(n):
        # run = jumlah sq True dalam jendela (i-48 .. i-1)
        if i - 1 >= 0 and sq[i - 1]:
            run += 1
        if i - 1 - SQUEEZE_WINDOW >= 0 and sq[i - 1 - SQUEEZE_WINDOW]:
            run -= 1
        sq24[i] = run > 0
    return {"mid": mid, "upper": upper, "lower": lower, "bw": bw,
            "ema": ema, "sq": sq, "sq24": sq24}

# ------------------------------------------------------------------ engine
def run_combo(data, ind, squeeze_on, sl_mode):
    """Jalankan satu kombinasi pada semua simbol.
    squeeze_on: bool; sl_mode: 'ema' | 'brk' | 'mid'.
    Mengembalikan dict trades + funnel + diagnostics.
    """
    trades = []
    funnel = Counter()
    open_left = 0
    for sym in SYMBOLS:
        candles = data[sym]
        ix = ind[sym]
        mid, upper, lower = ix["mid"], ix["upper"], ix["lower"]
        ema, sq24 = ix["ema"], ix["sq24"]
        pos = None  # dict posisi open
        for i, c in enumerate(candles):
            if upper[i] is None or ema[i] is None:
                continue
            ts = c["ts"]
            in_window = WINDOW_START.timestamp() * 1000 <= ts \
                < WINDOW_END.timestamp() * 1000
            # --- kelola posisi open (hanya candle SETELAH entry)
            if pos is not None:
                k = i
                closed = False
                if pos["dir"] == "long":
                    if c["l"] <= pos["sl"]:
                        out = (pos["sl"] - pos["entry"]) / pos["risk"]
                        reason = "sl"
                        closed = True
                    elif c["c"] < c["o"] and c["c"] < upper[k]:
                        out = (c["c"] - pos["entry"]) / pos["risk"]
                        reason = "exit"
                        closed = True
                else:  # short
                    if c["h"] >= pos["sl"]:
                        out = (pos["entry"] - pos["sl"]) / pos["risk"]
                        reason = "sl"
                        closed = True
                    elif c["c"] > c["o"] and c["c"] > lower[k]:
                        out = (pos["entry"] - c["c"]) / pos["risk"]
                        reason = "exit"
                        closed = True
                if not closed and k - pos["entry_i"] >= TIMEOUT_CANDLES:
                    out = ((c["c"] - pos["entry"]) / pos["risk"]
                           if pos["dir"] == "long"
                           else (pos["entry"] - c["c"]) / pos["risk"])
                    reason = "timeout"
                    closed = True
                if closed:
                    pos["exit_ts"] = ts
                    pos["exit_price"] = (pos["sl"] if reason == "sl"
                                         else c["c"])
                    pos["outcome_R"] = round(out, 4)
                    pos["reason"] = reason
                    pos["hold_hours"] = round(
                        (ts - pos["entry_ts"]) / 3600000, 1)
                    pos["period"] = ("IS" if pos["entry_ts"]
                                     < IS_END.timestamp() * 1000 else "OOS")
                    trades.append(pos)
                    pos = None
                    # lanjut ke deteksi entry pada candle yang sama:
                    # posisi baru boleh dibuka di close candle ini bila
                    # sinyal breakout terpenuhi (sinyal dievaluasi dari
                    # close candle yang sama).
                else:
                    continue  # masih open -> tidak cari entry baru
            # --- deteksi entry (hanya bila flat & dalam jendela)
            if not in_window or pos is not None:
                continue
            o, cl = c["o"], c["c"]
            direction = None
            # A-H1: breakout segar — body menyeberang dari dalam band.
            if o <= upper[i] < cl and cl > ema[i]:
                direction = "long"
                funnel["breakout_long"] += 1
            elif o >= lower[i] > cl and cl < ema[i]:
                direction = "short"
                funnel["breakout_short"] += 1
            else:
                # hitung close-di-luar-band tanpa penyeberangan segar
                # (diagnostik: band-walk candle)
                if cl > upper[i] and cl > ema[i]:
                    funnel["close_beyond_long"] += 1
                elif cl < lower[i] and cl < ema[i]:
                    funnel["close_beyond_short"] += 1
                continue
            funnel["signals"] += 1
            if squeeze_on and not sq24[i]:
                funnel["blocked_no_squeeze"] += 1
                continue
            # SL (ditetapkan dari candle entry i)
            if sl_mode == "ema":
                sl = ema[i]
            elif sl_mode == "brk":
                sl = c["l"] if direction == "long" else c["h"]
            else:  # mid
                sl = mid[i]
            risk = abs(cl - sl)
            if risk <= 0:
                funnel["skipped_zero_risk"] += 1
                continue
            funnel["entries"] += 1
            pos = {"symbol": sym, "dir": direction, "direction": direction,
                   "entry": cl, "sl": sl, "risk": risk,
                   "entry_ts": ts, "entry_i": i,
                   "entry_upper": upper[i], "entry_lower": lower[i],
                   "entry_mid": mid[i], "entry_ema": ema[i],
                   "squeeze24": bool(sq24[i]), "sl_mode": sl_mode,
                   "squeeze_on": squeeze_on}
        if pos is not None:
            open_left += 1
    return {"trades": trades, "funnel": dict(funnel),
            "open_left": open_left}
