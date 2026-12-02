#!/usr/bin/env python3
"""L20 Ronde 1 — EMA 9/21 (tren pendek) & EMA 50/200 (rezim pasar), BTC/USDT H4.
EMA dihitung sendiri dari harga close (tanpa library trading).
Latihan: posisi harga terhadap tiap EMA, susunan EMA atas-ke-bawah,
3 momen persilangan EMA 9/21, apakah searah EMA 200, hasil 5 candle berikut.
Data nyata: data/btcusdt_4h.json (200 candle, 18 Okt - 21 Nov 2026).
"""
import json
from datetime import datetime, timezone

DATA = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21/data/btcusdt_4h.json"

klines = json.load(open(DATA))
closes = [float(k[4]) for k in klines]
times = [datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc) for k in klines]
n = len(closes)
print(f"Data: BTC/USDT H4, {n} candle, {times[0]} s/d {times[-1]} (UTC)")
print(f"Close pertama: {closes[0]:.2f} | Close terakhir: {closes[-1]:.2f}")


def ema(values, period):
    out = [None] * len(values)
    k = 2 / (period + 1)
    out[0] = values[0]
    for i in range(1, len(values)):
        out[i] = values[i] * k + out[i - 1] * (1 - k)
    return out


e9, e21, e50, e200 = ema(closes, 9), ema(closes, 21), ema(closes, 50), ema(closes, 200)

# --- 1) Posisi harga terhadap tiap EMA + susunan EMA (candle terakhir) ---
print("\n--- Posisi akhir (candle terakhir, 2026-11-21 00:00 UTC) ---")
last = n - 1
for name, e in (("EMA 9", e9), ("EMA 21", e21), ("EMA 50", e50), ("EMA 200", e200)):
    pos = "DI ATAS" if closes[last] > e[last] else "DI BAWAH"
    dev = (closes[last] - e[last]) / e[last] * 100
    print(f"  Harga {closes[last]:.2f} {pos} {name} {e[last]:.2f} (deviasi {dev:+.2f}%)")
order = sorted((("EMA 9", e9[last]), ("EMA 21", e21[last]),
                ("EMA 50", e50[last]), ("EMA 200", e200[last])),
               key=lambda x: -x[1])
print("Susunan EMA dari atas ke bawah: " + " > ".join(f"{nm} {v:.0f}" for nm, v in order))
print("-> Susunan terbalik (EMA 9 paling bawah, EMA 200 paling atas) = rezim BEARISH "
      "yang selaras: tren pendek, menengah, dan panjang semua turun.")

# Posisi harga vs EMA sepanjang periode (persentase waktu di atas tiap EMA)
print("\n--- Sepanjang 200 candle: % waktu harga di atas tiap EMA ---")
for name, e in (("EMA 9", e9), ("EMA 21", e21), ("EMA 50", e50), ("EMA 200", e200)):
    above = sum(1 for i in range(n) if closes[i] > e[i])
    print(f"  {name}: {above}/{n} candle ({above/n*100:.0f}%) di atas")

# --- 2) 3 momen persilangan EMA 9/21 ---
print("\n--- Persilangan EMA 9/21 (semua yang terdeteksi) ---")
crosses = []
for i in range(1, n):
    d_prev = e9[i - 1] - e21[i - 1]
    d_now = e9[i] - e21[i]
    if d_prev * d_now < 0:
        crosses.append((i, "GOLDEN (9 ke atas 21)" if d_now > 0 else "DEATH (9 ke bawah 21)"))
print(f"Total persilangan EMA 9/21: {len(crosses)}")
for i, kind in crosses:
    print(f"  {times[i].strftime('%Y-%m-%d %H:%M')} UTC | {kind} | close {closes[i]:.2f} | "
          f"EMA9 {e9[i]:.2f} | EMA21 {e21[i]:.2f} | EMA200 {e200[i]:.2f}")

# --- 3) Tiga momen pertama: searah/melawan EMA 200 + hasil 5 candle berikut ---
print("\n--- 3 momen persilangan pertama: searah EMA 200? Hasil 5 candle berikut? ---")
for i, kind in crosses[:3]:
    bullish_cross = "GOLDEN" in kind
    above200 = closes[i] > e200[i]
    aligned = (bullish_cross and above200) or (not bullish_cross and not above200)
    arah = "SEARAH EMA 200" if aligned else "MELAWAN EMA 200"
    c5 = closes[i + 5] if i + 5 < n else None
    chg = (c5 - closes[i]) / closes[i] * 100 if c5 else None
    # harga tertinggi/terendah 5 candle berikut vs arah cross
    window = closes[i + 1:i + 6]
    follow = "lanjut searah cross" if ((bullish_cross and c5 > closes[i]) or
                                       (not bullish_cross and c5 < closes[i])) else "BERBALIK / gagal lanjut"
    print(f"  {times[i].strftime('%Y-%m-%d %H:%M')} UTC | {kind}")
    print(f"    Harga {closes[i]:.2f} vs EMA200 {e200[i]:.2f} -> "
          f"{'di atas' if above200 else 'di bawah'} EMA 200 -> {arah}")
    print(f"    5 candle berikut: close {c5:.2f} ({chg:+.2f}%), "
          f"high {max(window):.2f}, low {min(window):.2f} -> {follow}")

# --- 4) Statistik semua cross: searah vs melawan EMA 200, hasil 5 candle ---
print("\n--- Statistik semua persilangan EMA 9/21 (hasil 5 candle berikut) ---")
stats = {"searah": [], "melawan": []}
for i, kind in crosses:
    if i + 5 >= n:
        continue
    bullish_cross = "GOLDEN" in kind
    above200 = closes[i] > e200[i]
    aligned = (bullish_cross and above200) or (not bullish_cross and not above200)
    ret = (closes[i + 5] - closes[i]) / closes[i] * 100
    ok = (ret > 0) if bullish_cross else (ret < 0)
    stats["searah" if aligned else "melawan"].append((ok, ret))
for k, v in stats.items():
    if v:
        wins = sum(1 for ok, _ in v if ok)
        avg = sum(r for _, r in v) / len(v)
        print(f"  {k.upper()}: {len(v)} cross, {wins} lanjut searah setelah 5 candle "
              f"({wins/len(v)*100:.0f}%), rata-rata return 5 candle {avg:+.2f}%")
print("\n--- Ringkasan ---")
print("- Rezim akhir: harga di bawah SEMUA EMA (9/21/50/200) dengan susunan terbalik")
print("  EMA 200 > EMA 50 > EMA 21 > EMA 9 = bearish selaras.")
print("- Cross EMA 9/21 yang MELAWAN EMA 200 (harga di bawah EMA 200 tapi golden cross)")
print("  adalah whipsaw: materi mengingatkan EMA 9/21 buruk di sideways dan golden/death")
print("  cross sering muncul setelah sebagian besar pergerakan terjadi (lagging).")
print("- Catatan data: EMA 200 di awal periode masih pemanasan (seed = close pertama);")
print("  cross di 19-20 Okt jangan dibaca sebagai sinyal rezim.")
