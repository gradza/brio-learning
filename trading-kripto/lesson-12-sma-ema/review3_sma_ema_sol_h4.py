#!/usr/bin/env python3
"""L12 Ronde 3 (variasi mandiri — generateReviewRound tidak bisa dipanggil
dari subagent; pola sama seperti RINGKASAN-01-02.md kemarin).
Aset/TF BERBEDA dari R1 (BTC H4) dan R2 (ETH H1): SOL/USDT H4.
Sudut baru: bandingkan JUMLAH persilangan (whipsaw) antar periode 20 vs 200
dan hitung berapa % persilangan SMA20/EMA20 yang berbalik dalam 5 candle
berikutnya (sinyal palsu). SMA/EMA dihitung sendiri dari close.
Data: data/solusdt_4h.json (200 candle).
"""
import json
from datetime import datetime, timezone

DATA = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21/data/solusdt_4h.json"

klines = json.load(open(DATA))
closes = [float(k[4]) for k in klines]
times = [datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc) for k in klines]
n = len(closes)
print(f"Data: SOL/USDT H4, {n} candle, {times[0]} s/d {times[-1]} (UTC)")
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
print(f"SMA 20 : {sma20[-1]:.2f} | EMA 20 : {ema20[-1]:.2f}")
print(f"SMA 200: {sma200[-1]:.2f} (hanya di candle terakhir) | EMA 200: {ema200[-1]:.2f}")
print(f"Close terakhir {closes[-1]:.2f}: "
      f"{'di bawah semua MA' if closes[-1] < min(sma20[-1], ema20[-1], sma200[-1], ema200[-1]) else 'posisi campuran'}")

print("\n--- 5 momen pertama harga memotong SMA 20 / EMA 20 ---")
crosses = []
for i in range(20, n):
    for name, ma in (("SMA20", sma20), ("EMA20", ema20)):
        if (closes[i - 1] - ma[i - 1]) * (closes[i] - ma[i]) < 0:
            crosses.append((i, name, "ke ATAS" if closes[i] > ma[i] else "ke BAWAH"))
for i, name, arah in crosses[:12]:
    print(f"  {times[i].strftime('%Y-%m-%d %H:%M')} UTC | close {closes[i]:.2f} | memotong {name} {arah}")
print(f"Total persilangan (SMA20+EMA20): {len(crosses)}")

print("\n--- Kecepatan reaksi (lag MA setelah titik balik harga) ---")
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
    print(f"  {name}: lag = {vals} | rata-rata {sum(vals)/len(vals):.1f} candle "
          f"(dari {len(vals)} titik balik terukur)")

print("\n--- Harga vs EMA 200 ---")
ec = []
for i in range(1, n):
    if (closes[i - 1] - ema200[i - 1]) * (closes[i] - ema200[i]) < 0:
        ec.append((i, "ke ATAS" if closes[i] > ema200[i] else "ke BAWAH"))
print(f"Persilangan harga vs EMA 200: {len(ec)} kali")
for i, arah in ec:
    print(f"  {times[i].strftime('%Y-%m-%d %H:%M')} UTC | close {closes[i]:.2f} | {arah}")

print("\n--- Sudut baru R3: berapa % persilangan yang BERBALIK dalam 5 candle (sinyal palsu)? ---")
false20 = total20 = 0
for i, name, arah in crosses:
    if i + 5 >= n:
        continue
    total20 += 1
    up = arah == "ke ATAS"
    # persilangan "berbalik" bila 5 candle kemudian harga kembali ke sisi berlawanan
    # dari arah cross terhadap garis yang sama
    ma = sma20 if name == "SMA20" else ema20
    if (up and closes[i + 5] < ma[i + 5]) or (not up and closes[i + 5] > ma[i + 5]):
        false20 += 1
print(f"  Persilangan SMA20/EMA20: {false20}/{total20} berbalik dalam 5 candle "
      f"({false20/total20*100:.0f}% sinyal palsu menurut ukuran ini)")
false200 = total200 = 0
for i, arah in ec:
    if i + 5 >= n:
        continue
    total200 += 1
    up = arah == "ke ATAS"
    if (up and closes[i + 5] < ema200[i + 5]) or (not up and closes[i + 5] > ema200[i + 5]):
        false200 += 1
print(f"  Persilangan EMA 200: {false200}/{total200} berbalik dalam 5 candle "
      f"({false200/total200*100:.0f}% bila ada)" if total200 else "  EMA 200: tidak ada cross terukur")

print("\n--- Konteks 5 persilangan pertama: tren jelas atau sideways? ---")
shown, used = 0, set()
for i, name, arah in crosses:
    if i in used:
        continue
    used.add(i)
    slope_pct = (ema20[i] - ema20[i - 5]) / ema20[i - 5] * 100 if i >= 5 else 0
    dev_pct = (closes[i] - ema20[i]) / ema20[i] * 100
    ctx = "TREN JELAS" if abs(slope_pct) > 0.5 else "SIDEWAYS/CHOPPY"
    print(f"  {times[i].strftime('%Y-%m-%d %H:%M')} UTC | {name} {arah} | "
          f"slope EMA20 5-candle {slope_pct:+.2f}% | deviasi {dev_pct:+.2f}% | {ctx}")
    shown += 1
    if shown >= 5:
        break

print("\n--- Kuis latihan (data nyata) ---")
print("Q: Garis MA mana yang paling jarang disilangi harga pada SOL H4 ini, dan mengapa?")
print(f"A: EMA 200 (hanya {len(ec)} kali) vs SMA20/EMA20 ({len(crosses)} kali).")
print("   Penalaran: MA periode panjang bergerak lambat dan halus, jadi harga")
print("   jarang bolak-balik menembusnya; MA 20 yang responsif justru sering")
print("   disilangi saat harga choppy — persis peringatan materi bahwa MA")
print("   bekerja buruk di ranging dan crossover selalu terlambat.")
print("\nCatatan jujur: EMA 200 awal periode masih pemanasan (seed = close pertama);")
print("SMA 200 hanya terdefinisi di candle terakhir karena data cuma 200 candle.")
