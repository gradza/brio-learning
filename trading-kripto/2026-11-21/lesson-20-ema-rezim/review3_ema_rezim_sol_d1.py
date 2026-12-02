#!/usr/bin/env python3
"""L20 Ronde 3 (variasi mandiri — generateReviewRound tidak bisa dipanggil
dari subagent; pola sama seperti RINGKASAN-01-02.md kemarin).
Aset/TF BERBEDA dari R1 (BTC H4) dan R2 (ETH H4): SOL/USDT D1.
Sudut baru: bandingkan rezim D1 vs H4 (multi-timeframe) + ukur jarak harga
ke EMA 200 sebagai ukuran "seberapa jauh dari rezim".
EMA dihitung sendiri dari close. Data: data/solusdt_1d.json (120 candle).
PERINGATAN DATA: hanya 120 candle D1, jadi EMA 200 masih 30% bobot seed
((1-2/201)^120 = 0,30) — nilainya BELUM STABIL dan hanya dipakai sebagai
perkiraan kasar, bukan garis rezim yang dapat dipercaya penuh.
"""
import json
from datetime import datetime, timezone

DATA = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21/data/solusdt_1d.json"

klines = json.load(open(DATA))
closes = [float(k[4]) for k in klines]
times = [datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc) for k in klines]
n = len(closes)
print(f"Data: SOL/USDT D1, {n} candle, {times[0].date()} s/d {times[-1].date()} (UTC)")
print(f"Close pertama: {closes[0]:.2f} | Close terakhir: {closes[-1]:.2f}")
print(f"Bobot seed pada EMA 200 setelah {n} candle: {(1-2/201)**n:.2f} "
      f"-> EMA 200 BELUM STABIL, pakai sebagai perkiraan kasar saja")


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
for name, e in (("EMA 9", e9), ("EMA 21", e21), ("EMA 50", e50), ("EMA 200*", e200)):
    pos = "DI ATAS" if closes[last] > e[last] else "DI BAWAH"
    dev = (closes[last] - e[last]) / e[last] * 100
    print(f"  Harga {closes[last]:.2f} {pos} {name} {e[last]:.2f} (deviasi {dev:+.2f}%)")
order = sorted((("EMA 9", e9[last]), ("EMA 21", e21[last]),
                ("EMA 50", e50[last]), ("EMA 200*", e200[last])),
               key=lambda x: -x[1])
print("Susunan EMA dari atas ke bawah: " + " > ".join(f"{nm} {v:.2f}" for nm, v in order))

print("\n--- Sepanjang 120 candle: % waktu harga di atas tiap EMA ---")
for name, e in (("EMA 9", e9), ("EMA 21", e21), ("EMA 50", e50), ("EMA 200*", e200)):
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
    print(f"  {times[i].strftime('%Y-%m-%d')} | {kind} | close {closes[i]:.2f} | "
          f"EMA9 {e9[i]:.2f} | EMA21 {e21[i]:.2f} | EMA200* {e200[i]:.2f}")

print("\n--- 3 momen persilangan pertama: searah EMA 200*? Hasil 5 candle berikut? ---")
for i, kind in crosses[:3]:
    bullish_cross = "GOLDEN" in kind
    above200 = closes[i] > e200[i]
    aligned = (bullish_cross and above200) or (not bullish_cross and not above200)
    arah = "SEARAH EMA 200*" if aligned else "MELAWAN EMA 200*"
    c5 = closes[i + 5] if i + 5 < n else None
    chg = (c5 - closes[i]) / closes[i] * 100 if c5 else None
    window = closes[i + 1:i + 6]
    follow = "lanjut searah cross" if ((bullish_cross and c5 > closes[i]) or
                                       (not bullish_cross and c5 < closes[i])) else "BERBALIK / gagal lanjut"
    print(f"  {times[i].strftime('%Y-%m-%d')} | {kind}")
    print(f"    Harga {closes[i]:.2f} vs EMA200* {e200[i]:.2f} -> "
          f"{'di atas' if above200 else 'di bawah'} EMA 200* -> {arah}")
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

print("\n--- Sudut baru R3: jarak harga ke EMA 200* sebagai ukuran jarak dari rezim ---")
devs = [(closes[i] - e200[i]) / e200[i] * 100 for i in range(n)]
print(f"  Deviasi harga-EMA200*: maks {max(devs):+.1f}%, min {min(devs):+.1f}%, "
      f"akhir {devs[-1]:+.1f}%")
print("  Harga D1 SOL berakhir jauh di bawah EMA 200* (-23% lebih), mirip BTC H4 R1")
print("  (-20%) dan ETH H4 R2 (-23%): ketiga aset selaras bearish di akhir periode.")

print("\n--- Kuis latihan (data nyata) ---")
print("Q: Mengapa EMA 200 pada SOL D1 ini (120 candle) kurang dapat dipercaya dibanding EMA 200 BTC H4 R1 (200 candle)?")
print("A: Karena EMA 200 butuh ~200 candle untuk 'melupakan' seed awal; setelah 120")
print("   candle bobot seed masih ~30%, sedangkan setelah 200 candle tinggal ~13%.")
print("   Penalaran: k = 2/201, bobot seed = (1-k)^n. Makin sedikit candle dibanding")
print("   periode, makin besar pengaruh harga pertama — garisnya lebih mencerminkan")
print("   titik awal data daripada rezim pasar yang sebenarnya.")
print("\nCatatan jujur: semua kesimpulan yang memakai EMA 200* di file ini bersifat")
print("perkiraan kasar; untuk rezim SOL D1 yang valid butuh data D1 lebih panjang.")
