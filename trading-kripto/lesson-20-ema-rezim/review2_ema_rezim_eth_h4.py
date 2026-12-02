#!/usr/bin/env python3
"""L20 Ronde 2 (variasi mandiri — generateReviewRound tidak bisa dipanggil
dari subagent; pola sama seperti RINGKASAN-01-02.md kemarin).
Aset BERBEDA dari R1: ETH/USDT H4 (bukan BTC H4).
Latihan sama: EMA 9/21/50/200, posisi harga vs tiap EMA, susunan EMA,
3 momen persilangan EMA 9/21, searah/melawan EMA 200, hasil 5 candle berikut.
EMA dihitung sendiri dari close. Data: data/ethusdt_4h.json (200 candle).
"""
import json
from datetime import datetime, timezone

DATA = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21/data/ethusdt_4h.json"

klines = json.load(open(DATA))
closes = [float(k[4]) for k in klines]
times = [datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc) for k in klines]
n = len(closes)
print(f"Data: ETH/USDT H4, {n} candle, {times[0]} s/d {times[-1]} (UTC)")
print(f"Close pertama: {closes[0]:.2f} | Close terakhir: {closes[-1]:.2f}")


def ema(values, period):
    out = [None] * len(values)
    k = 2 / (period + 1)
    out[0] = values[0]
    for i in range(1, len(values)):
        out[i] = values[i] * k + out[i - 1] * (1 - k)
    return out


e9, e21, e50, e200 = ema(closes, 9), ema(closes, 21), ema(closes, 50), ema(closes, 200)

print("\n--- Posisi akhir (candle terakhir) ---")
last = n - 1
for name, e in (("EMA 9", e9), ("EMA 21", e21), ("EMA 50", e50), ("EMA 200", e200)):
    pos = "DI ATAS" if closes[last] > e[last] else "DI BAWAH"
    dev = (closes[last] - e[last]) / e[last] * 100
    print(f"  Harga {closes[last]:.2f} {pos} {name} {e[last]:.2f} (deviasi {dev:+.2f}%)")
order = sorted((("EMA 9", e9[last]), ("EMA 21", e21[last]),
                ("EMA 50", e50[last]), ("EMA 200", e200[last])),
               key=lambda x: -x[1])
print("Susunan EMA dari atas ke bawah: " + " > ".join(f"{nm} {v:.0f}" for nm, v in order))

print("\n--- Sepanjang 200 candle: % waktu harga di atas tiap EMA ---")
for name, e in (("EMA 9", e9), ("EMA 21", e21), ("EMA 50", e50), ("EMA 200", e200)):
    above = sum(1 for i in range(n) if closes[i] > e[i])
    print(f"  {name}: {above}/{n} candle ({above/n*100:.0f}%) di atas")

print("\n--- Persilangan EMA 9/21 ---")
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

print("\n--- 3 momen persilangan pertama: searah EMA 200? Hasil 5 candle berikut? ---")
for i, kind in crosses[:3]:
    bullish_cross = "GOLDEN" in kind
    above200 = closes[i] > e200[i]
    aligned = (bullish_cross and above200) or (not bullish_cross and not above200)
    arah = "SEARAH EMA 200" if aligned else "MELAWAN EMA 200"
    c5 = closes[i + 5] if i + 5 < n else None
    chg = (c5 - closes[i]) / closes[i] * 100 if c5 else None
    window = closes[i + 1:i + 6]
    follow = "lanjut searah cross" if ((bullish_cross and c5 > closes[i]) or
                                       (not bullish_cross and c5 < closes[i])) else "BERBALIK / gagal lanjut"
    print(f"  {times[i].strftime('%Y-%m-%d %H:%M')} UTC | {kind}")
    print(f"    Harga {closes[i]:.2f} vs EMA200 {e200[i]:.2f} -> "
          f"{'di atas' if above200 else 'di bawah'} EMA 200 -> {arah}")
    print(f"    5 candle berikut: close {c5:.2f} ({chg:+.2f}%), "
          f"high {max(window):.2f}, low {min(window):.2f} -> {follow}")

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
    else:
        print(f"  {k.upper()}: 0 cross")

print("\n--- Kuis latihan (data nyata) ---")
print("Q: Pada ETH H4 ini, rezim pasar di akhir periode itu bullish atau bearish menurut EMA 200, dan buktinya?")
print(f"A: BEARISH. Harga akhir {closes[-1]:.2f} berada {((closes[-1]/e200[-1])-1)*100:+.1f}% di bawah EMA 200 "
      f"({e200[-1]:.2f}), dan susunan EMA terbalik (200 > 50 > 21 > 9).")
print("   Penalaran: materi — harga di bawah EMA 200 = rezim bearish jangka panjang;")
print("   susunan EMA dari atas ke bawah 200/50/21/9 adalah susunan bearish selaras.")
print("\nCatatan jujur: EMA 200 awal periode masih pemanasan (seed = close pertama);")
print("cross 9/21 di hari pertama jangan dibaca sebagai sinyal rezim.")
