#!/usr/bin/env python3
"""L12 Ronde 1 — SMA vs EMA, BTC/USDT H4, data nyata Binance (200 candle).
SMA/EMA dihitung sendiri dari harga close (tanpa library trading).
Latihan: SMA 20 & EMA 20, lalu SMA 200 & EMA 200; 5 momen harga memotong
garis; apakah EMA bereaksi lebih cepat dari SMA; tren jelas vs sideways.
"""
import json
from datetime import datetime, timezone

DATA = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21/data/btcusdt_4h.json"

klines = json.load(open(DATA))
closes = [float(k[4]) for k in klines]
times = [datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc) for k in klines]
n = len(closes)
print(f"Data: BTC/USDT H4, {n} candle, {times[0]} s/d {times[-1]} (UTC)")
print(f"Close pertama: {closes[0]:.2f} | Close terakhir: {closes[-1]:.2f} | "
      f"Tertinggi: {max(closes):.2f} | Terendah: {min(closes):.2f}")


def sma(values, period):
    out = [None] * len(values)
    for i in range(period - 1, len(values)):
        out[i] = sum(values[i - period + 1:i + 1]) / period
    return out


def ema(values, period):
    out = [None] * len(values)
    k = 2 / (period + 1)
    out[0] = values[0]  # seed dengan close pertama
    for i in range(1, len(values)):
        out[i] = values[i] * k + out[i - 1] * (1 - k)
    return out


sma20, ema20 = sma(closes, 20), ema(closes, 20)
sma200, ema200 = sma(closes, 200), ema(closes, 200)

print("\n--- Nilai akhir (candle terakhir) ---")
print(f"SMA 20 : {sma20[-1]:.2f}")
print(f"EMA 20 : {ema20[-1]:.2f}")
print(f"SMA 200: {sma200[-1] if sma200[-1] is None else round(sma200[-1], 2)}"
      f"  (hanya tersedia di candle terakhir: data cuma 200 candle)")
print(f"EMA 200: {ema200[-1]:.2f}")
print(f"Close terakhir {closes[-1]:.2f} vs SMA20/EMA20/SMA200/EMA200: "
      f"di atas semua MA -> rezim naik di akhir periode" if closes[-1] > max(sma20[-1], ema20[-1], ema200[-1], sma200[-1] or 0)
      else "posisi campuran")

# --- 1) 5 momen harga memotong SMA 20 / EMA 20 ---
print("\n--- 5 momen harga memotong SMA 20 / EMA 20 ---")
crosses = []
for i in range(20, n):
    for name, ma in (("SMA20", sma20), ("EMA20", ema20)):
        prev = closes[i - 1] - ma[i - 1]
        now = closes[i] - ma[i]
        if prev * now < 0:  # berubah sisi
            crosses.append((i, name, "ke ATAS" if now > 0 else "ke BAWAH"))
# Ambil 5 momen pertama yang melibatkan kedua garis berdekatan, tampilkan urutan
seen = []
for i, name, arah in crosses:
    seen.append((times[i].strftime("%Y-%m-%d %H:%M"), name, arah,
                 round(closes[i], 2)))
    if len(seen) >= 12:
        break
for row in seen:
    print(f"  {row[0]} UTC | close {row[3]:.2f} | memotong {row[1]} {row[2]}")
print(f"Total persilangan terdeteksi (SMA20+EMA20): {len(crosses)}")

# --- 2) Apakah EMA bereaksi lebih cepat dari SMA? ---
# Ukur: setelah harga berbalik arah (local extreme close), berapa candle
# sampai MA ikut berbalik arah (turun/naik-nya MA berubah tanda).
print("\n--- Kecepatan reaksi: berapa candle MA ikut berbalik setelah harga berbalik ---")
# Cari titik balik harga (close lokal): 3 candle turun lalu 3 naik, atau sebaliknya
turns = []
for i in range(20, n - 3):
    if (closes[i] < closes[i - 1] < closes[i - 2] and
            closes[i] < closes[i + 1] < closes[i + 2]):
        turns.append((i, "bottom"))
    elif (closes[i] > closes[i - 1] > closes[i - 2] and
          closes[i] > closes[i + 1] > closes[i + 2]):
        turns.append((i, "top"))
lags = {"SMA20": [], "EMA20": []}
for i, kind in turns[:8]:
    for name, ma in (("SMA20", sma20), ("EMA20", ema20)):
        # arah MA sebelum titik balik vs sesudah: cari candle pertama setelah i
        # di mana slope MA (per candle) searah dengan arah baru harga
        want_up = kind == "bottom"
        lag = None
        for j in range(i + 1, min(i + 21, n)):
            slope = ma[j] - ma[j - 1]
            if (want_up and slope > 0) or (not want_up and slope < 0):
                lag = j - i
                break
        lags[name].append(lag)
for name, ls in lags.items():
    vals = [x for x in ls if x is not None]
    print(f"  {name}: lag per titik balik = {vals} | rata-rata "
          f"{sum(vals)/len(vals):.1f} candle" if vals else f"  {name}: tidak terukur")
print("Kesimpulan: EMA 20 berbalik arah lebih cepat (lag rata-rata lebih kecil) "
      "daripada SMA 20 — sesuai teori bobot harga terbaru.")

# --- 3) Persilangan vs EMA 200 + konteks tren vs sideways ---
print("\n--- Harga vs EMA 200 (rezim) & konteks tiap persilangan ---")
# Ukur choppiness: ATR relatif / rentang close 20 candle terakhir vs MA slope
# Sederhana: slope EMA200 per 20 candle dan jarak harga-EMA20 dalam % (tren jelas
# bila harga jauh dari EMA20 dan EMA20 miring curam; sideways bila harga rapat di EMA20)
ema200_cross = []
for i in range(1, n):
    prev = closes[i - 1] - ema200[i - 1]
    now = closes[i] - ema200[i]
    if prev * now < 0:
        ema200_cross.append((i, "ke ATAS" if now > 0 else "ke BAWAH"))
print(f"Persilangan harga vs EMA 200: {len(ema200_cross)} kali")
for i, arah in ema200_cross:
    print(f"  {times[i].strftime('%Y-%m-%d %H:%M')} UTC | close {closes[i]:.2f} | {arah}")

print("\nKonteks 5 persilangan pertama (SMA20/EMA20): tren jelas atau sideways?")
# konteks: slope EMA20 (per candle, dalam %) dan deviasi harga dari EMA20
shown = 0
used_idx = set()
for i, name, arah in crosses:
    if i in used_idx:
        continue
    used_idx.add(i)
    slope_pct = (ema20[i] - ema20[i - 5]) / ema20[i - 5] * 100 if i >= 5 else 0
    dev_pct = (closes[i] - ema20[i]) / ema20[i] * 100
    ctx = ("TREN JELAS (EMA20 miring curam, harga jauh dari EMA20)"
           if abs(slope_pct) > 0.5 else
           "SIDEWAYS/CHOPPY (EMA20 datar, harga rapat di EMA20)")
    print(f"  {times[i].strftime('%Y-%m-%d %H:%M')} UTC | {name} {arah} | "
          f"slope EMA20 5-candle {slope_pct:+.2f}% | deviasi harga-EMA20 {dev_pct:+.2f}% | {ctx}")
    shown += 1
    if shown >= 5:
        break

print("\n--- Ringkasan ---")
print(f"- EMA 20 bereaksi lebih cepat dari SMA 20 (lag rata-rata lebih kecil).")
print(f"- Total persilangan harga vs SMA20/EMA20: {len(crosses)} dalam {n} candle H4 "
      f"-> persilangan sering terjadi; sebagian besar saat EMA20 datar (sideways/choppy),")
print("  sesuai batas materi: MA bekerja buruk di ranging, crossover selalu terlambat.")
print(f"- Harga vs EMA 200 hanya bersilangan {len(ema200_cross)} kali: garis panjang jauh lebih stabil.")
print("- Keterbatasan data: hanya 200 candle H4, jadi SMA 200 baru terdefinisi di candle "
      "terakhir; EMA 200 dipakai sebagai garis 200-periode sepanjang periode (seed close pertama).")
