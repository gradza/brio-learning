#!/usr/bin/env python3
"""L12 Ronde 2 (variasi mandiri — generateReviewRound tidak bisa dipanggil
dari subagent; pola sama seperti RINGKASAN-01-02.md kemarin).
Aset/TF BERBEDA dari R1: ETH/USDT H1 (bukan BTC H4).
Latihan sama: SMA 20 & EMA 20, lalu SMA 200 & EMA 200; 5 momen harga
memotong garis; apakah EMA bereaksi lebih cepat; tren jelas vs sideways.
SMA/EMA dihitung sendiri dari close. Data: data/ethusdt_1h.json (200 candle).
"""
import json
from datetime import datetime, timezone

DATA = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21/data/ethusdt_1h.json"

klines = json.load(open(DATA))
closes = [float(k[4]) for k in klines]
times = [datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc) for k in klines]
n = len(closes)
print(f"Data: ETH/USDT H1, {n} candle, {times[0]} s/d {times[-1]} (UTC)")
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
    out[0] = values[0]
    for i in range(1, len(values)):
        out[i] = values[i] * k + out[i - 1] * (1 - k)
    return out


sma20, ema20 = sma(closes, 20), ema(closes, 20)
sma200, ema200 = sma(closes, 200), ema(closes, 200)

print("\n--- Nilai akhir (candle terakhir) ---")
print(f"SMA 20 : {sma20[-1]:.2f}")
print(f"EMA 20 : {ema20[-1]:.2f}")
print(f"SMA 200: {sma200[-1]:.2f} (hanya tersedia di candle terakhir: data cuma 200 candle)")
print(f"EMA 200: {ema200[-1]:.2f}")
print(f"Close terakhir {closes[-1]:.2f} vs semua MA: "
      f"{'di bawah semua MA' if closes[-1] < min(sma20[-1], ema20[-1], sma200[-1], ema200[-1]) else 'posisi campuran'}")

print("\n--- 5 momen pertama harga memotong SMA 20 / EMA 20 ---")
crosses = []
for i in range(20, n):
    for name, ma in (("SMA20", sma20), ("EMA20", ema20)):
        prev = closes[i - 1] - ma[i - 1]
        now = closes[i] - ma[i]
        if prev * now < 0:
            crosses.append((i, name, "ke ATAS" if now > 0 else "ke BAWAH"))
for i, name, arah in crosses[:12]:
    print(f"  {times[i].strftime('%Y-%m-%d %H:%M')} UTC | close {closes[i]:.2f} | memotong {name} {arah}")
print(f"Total persilangan (SMA20+EMA20): {len(crosses)}")

print("\n--- Kecepatan reaksi (lag MA setelah titik balik harga, 8 titik balik pertama) ---")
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
    print(f"  {name}: lag = {vals} | rata-rata {sum(vals)/len(vals):.1f} candle")

print("\n--- Harga vs EMA 200 ---")
ec = []
for i in range(1, n):
    if (closes[i - 1] - ema200[i - 1]) * (closes[i] - ema200[i]) < 0:
        ec.append((i, "ke ATAS" if closes[i] > ema200[i] else "ke BAWAH"))
print(f"Persilangan harga vs EMA 200: {len(ec)} kali")
for i, arah in ec:
    print(f"  {times[i].strftime('%Y-%m-%d %H:%M')} UTC | close {closes[i]:.2f} | {arah}")

print("\n--- Konteks 5 persilangan pertama: tren jelas atau sideways? ---")
shown, used = 0, set()
for i, name, arah in crosses:
    if i in used:
        continue
    used.add(i)
    slope_pct = (ema20[i] - ema20[i - 5]) / ema20[i - 5] * 100 if i >= 5 else 0
    dev_pct = (closes[i] - ema20[i]) / ema20[i] * 100
    ctx = ("TREN JELAS" if abs(slope_pct) > 0.5 else "SIDEWAYS/CHOPPY")
    print(f"  {times[i].strftime('%Y-%m-%d %H:%M')} UTC | {name} {arah} | "
          f"slope EMA20 5-candle {slope_pct:+.2f}% | deviasi {dev_pct:+.2f}% | {ctx}")
    shown += 1
    if shown >= 5:
        break

print("\n--- Kuis latihan (data nyata, untuk dicocokkan dengan kuis generateReviewRound) ---")
print("Q: Pada ETH/USDT H1 ini, close terakhir berada di mana terhadap SMA 200 dan EMA 200?")
print(f"A: Di bawah keduanya: close {closes[-1]:.2f} < SMA 200 {sma200[-1]:.2f} dan < EMA 200 {ema200[-1]:.2f}.")
print("   Penalaran: harga ETH jatuh sepanjang periode (dari "
      f"{closes[0]:.2f} ke {closes[-1]:.2f}, {(closes[-1]/closes[0]-1)*100:+.1f}%), "
      "sehingga di akhir periode harga berada di bawah MA panjang — rezim turun.")
print("\nCatatan jujur: EMA 200 di awal periode masih pemanasan (seed = close pertama);")
print("persilangan EMA 200 di hari pertama jangan dibaca sebagai sinyal rezim.")
