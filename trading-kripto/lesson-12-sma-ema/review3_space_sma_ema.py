#!/usr/bin/env python3
"""
PUTARAN 3 RESMI — L12 "Moving Average: SMA vs EMA" (id 12), reviewId 39
Trading Kripto 2026-11-21 — SOL/USDT M15, data nyata klines publik Binance.
Paper trading, tanpa uang asli, tanpa API key, tanpa order.

Latihan resmi: tampilkan SMA 10, EMA 10, SMA 50, EMA 50; cari 3 momen
pergerakan harga tajam + 3 momen sideways; untuk tiap momen catat:
  - keterlambatan SMA vs EMA dalam berbelok mengikuti harga (candle)
  - sinyal palsu (whipsaw) EMA vs SMA
  - kapan pilih EMA (entry cepat) vs SMA (konfirmasi tren)
Akhiri dengan aturan pribadi EMA vs SMA.
SMA/EMA dihitung sendiri dari close (tanpa library trading).
EMA di-seed dengan SMA dari N candle pertama (konvensi umum).
"""
import json, math
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21"
DATA = f"{BASE}/data/solusdt_15m.json"

def load(path):
    raw = json.load(open(path))
    rows = []
    for k in raw:
        rows.append({
            "t": datetime.fromtimestamp(k[0]/1000, tz=timezone.utc),
            "o": float(k[1]), "h": float(k[2]), "l": float(k[3]),
            "c": float(k[4]), "v": float(k[5]),
        })
    return rows

def sma(closes, n):
    out = [None]*len(closes)
    s = 0.0
    for i, c in enumerate(closes):
        s += c
        if i >= n: s -= closes[i-n]
        if i >= n-1: out[i] = s/n
    return out

def ema(closes, n):
    out = [None]*len(closes)
    k = 2/(n+1)
    seed = sum(closes[:n])/n
    out[n-1] = seed
    prev = seed
    for i in range(n, len(closes)):
        prev = closes[i]*k + prev*(1-k)
        out[i] = prev
    return out

def fmt(t): return t.strftime("%Y-%m-%d %H:%M UTC")

rows = load(DATA)
closes = [r["c"] for r in rows]
n = len(rows)
print(f"Data: SOL/USDT M15, {n} candle, {fmt(rows[0]['t'])} s/d {fmt(rows[-1]['t'])}")
print(f"Close pertama: {closes[0]:.2f} | Close terakhir: {closes[-1]:.2f} | "
      f"Tertinggi: {max(r['h'] for r in rows):.2f} | Terendah: {min(r['l'] for r in rows):.2f}")
print(f"Perubahan close awal->akhir: {(closes[-1]/closes[0]-1)*100:+.2f}%")

S10, E10 = sma(closes, 10), ema(closes, 10)
S50, E50 = sma(closes, 50), ema(closes, 50)
print(f"\nNilai akhir (candle terakhir): SMA10 {S10[-1]:.2f} | EMA10 {E10[-1]:.2f} | "
      f"SMA50 {S50[-1]:.2f} | EMA50 {E50[-1]:.2f} | Close {closes[-1]:.2f}")
print(f"Close vs SMA50: {(closes[-1]/S50[-1]-1)*100:+.2f}% | vs EMA50: {(closes[-1]/E50[-1]-1)*100:+.2f}%")

# ---------- 3 momen pergerakan tajam ----------
# Ukur gerakan 3-candle: (close[i] - close[i-3]) / close[i-3]; ambil 3 ekstrem
# yang tidak tumpang tindih (jarak >= 6 candle).
moves = []
for i in range(3, n):
    moves.append((abs(closes[i]/closes[i-3]-1), closes[i]/closes[i-3]-1, i))
moves.sort(reverse=True)
sharp = []
for a, r, i in moves:
    if all(abs(i-j) >= 6 for j in sharp):
        sharp.append(i)
    if len(sharp) == 3:
        break
sharp.sort()

def turn_lag(ma, t0, direction):
    """Candle pertama setelah t0 di mana slope MA berbelok searah 'direction'
    (+1 naik, -1 turun). Return lag dalam candle (None jika tak berbelok)."""
    for j in range(t0+1, n):
        if ma[j] is None or ma[j-1] is None:
            continue
        d = ma[j] - ma[j-1]
        if direction > 0 and d > 0:
            return j - t0
        if direction < 0 and d < 0:
            return j - t0
    return None

def count_crosses(ma, a, b):
    """Jumlah harga memotong MA di jendela [a, b)."""
    cnt = 0
    prev = None
    for j in range(a, b):
        if ma[j] is None:
            continue
        s = 1 if closes[j] >= ma[j] else -1
        if prev is not None and s != prev:
            cnt += 1
        prev = s
    return cnt

print("\n=== 3 MOMEN PERGERAKAN TAJAM (gerakan 3-candle terbesar, tidak tumpang tindih) ===")
for i in sharp:
    r = closes[i]/closes[i-3]-1
    # titik balik = candle ekstrem sebelum gerakan: low lokal (naik) / high lokal (turun)
    arah = "LONJAKAN NAIK" if r > 0 else "PENURUNAN CEPAT"
    direction = 1 if r > 0 else -1
    # cari titik balik: ekstrem close dalam 3 candle sebelum i
    seg = closes[max(0, i-3):i+1]
    t0 = max(0, i-3) + (seg.index(min(seg)) if direction > 0 else seg.index(max(seg)))
    lag_s10 = turn_lag(S10, t0, direction)
    lag_e10 = turn_lag(E10, t0, direction)
    lag_s50 = turn_lag(S50, t0, direction)
    lag_e50 = turn_lag(E50, t0, direction)
    print(f"\n{fmt(rows[t0]['t'])} -> {fmt(rows[i]['t'])} | {arah} {r*100:+.2f}% dalam 3 candle "
          f"(close {closes[t0]:.2f} -> {closes[i]:.2f})")
    print(f"  Titik balik harga: candle #{t0} ({fmt(rows[t0]['t'])})")
    print(f"  Lag berbelok MA10 : SMA10 = {lag_s10} candle | EMA10 = {lag_e10} candle "
          f"-> EMA lebih cepat {lag_s10-lag_e10 if lag_s10 is not None and lag_e10 is not None else '?'} candle")
    print(f"  Lag berbelok MA50 : SMA50 = {lag_s50} candle | EMA50 = {lag_e50} candle")
    # whipsaw di 12 candle setelah momen: berapa kali harga memotong MA bolak-balik
    a, b = i, min(n, i+12)
    ce, cs = count_crosses(E10, a, b), count_crosses(S10, a, b)
    print(f"  Sinyal palsu 12 candle setelah momen: harga memotong EMA10 {ce}x vs SMA10 {cs}x")

# ---------- 3 momen sideways ----------
# Jendela 16 candle, range = (max high - min low)/mean close; ambil 3 terendah tak tumpang tindih.
W = 16
windows = []
for a in range(50, n-W):
    seg = rows[a:a+W]
    rng = (max(r["h"] for r in seg) - min(r["l"] for r in seg)) / (sum(r["c"] for r in seg)/W)
    windows.append((rng, a))
windows.sort()
side = []
for rng, a in windows:
    if all(abs(a-b) >= W for b in side):
        side.append(a)
    if len(side) == 3:
        break
side.sort()

print("\n=== 3 MOMEN SIDEWAYS (jendela 16 candle dengan range tersempit) ===")
tot_e = tot_s = 0
for a in side:
    b = a + W
    seg = rows[a:b]
    rng = (max(r["h"] for r in seg) - min(r["l"] for r in seg)) / (sum(r["c"] for r in seg)/W)
    ce = count_crosses(E10, a, b)
    cs = count_crosses(S10, a, b)
    ce50 = count_crosses(E50, a, b)
    cs50 = count_crosses(S50, a, b)
    tot_e += ce; tot_s += cs
    drift = (closes[b-1]/closes[a]-1)*100
    print(f"\n{fmt(rows[a]['t'])} -> {fmt(rows[b-1]['t'])} | range {rng*100:.2f}% | "
          f"drift close {drift:+.2f}% | SMA50 slope {(S50[b-1]-S50[a])/S50[a]*100:+.2f}%")
    print(f"  Harga memotong EMA10 {ce}x vs SMA10 {cs}x dalam 16 candle "
          f"(EMA50 {ce50}x vs SMA50 {cs50}x)")
    print(f"  -> EMA10 menghasilkan {ce-cs} sinyal palsu LEBIH BANYAK dari SMA10 di jendela ini")

print(f"\nTotal whipsaw sideways (3 jendela, 48 candle): EMA10 = {tot_e}x | SMA10 = {tot_s}x "
      f"-> EMA {tot_e-tot_s}x lebih banyak")

# ---------- Statistik keseluruhan: persilangan harga vs MA ----------
print("\n=== STATISTIK KESELURUHAN (200 candle) ===")
for name, ma in [("EMA10", E10), ("SMA10", S10), ("EMA50", E50), ("SMA50", S50)]:
    print(f"  Harga memotong {name}: {count_crosses(ma, 50, n)}x (dari candle ke-50)")
# Berapa % persilangan EMA10 yang berbalik dalam 5 candle (sinyal palsu)?
def false_rate(ma):
    tot = rev = 0
    prev = None
    for j in range(50, n):
        if ma[j] is None: continue
        s = 1 if closes[j] >= ma[j] else -1
        if prev is not None and s != prev and j+5 < n:
            tot += 1
            # arah sinyal: harga naik ke atas MA -> lanjut naik jika close+5 > close
            if s > 0 and closes[j+5] < closes[j]: rev += 1
            if s < 0 and closes[j+5] > closes[j]: rev += 1
        prev = s
    return tot, rev
for name, ma in [("EMA10", E10), ("SMA10", S10)]:
    t, r = false_rate(ma)
    print(f"  Persilangan {name}: {t} total, {r} berbalik dalam 5 candle ({r/t*100:.0f}% sinyal palsu)")

print("""
=== ATURAN PRIBADI: KAPAN EMA, KAPAN SMA (dari data SOL M15 di atas — JUJUR) ===
HASIL PENGUKURAN (bukan klaim buku teks):
- Kecepatan berbelok MA10 setelah titik balik: SMA10 dan EMA10 SAMA
  (1-2 candle di ketiga momen tajam). Keunggulan kecepatan EMA baru terlihat
  di MA50: momen 1 EMA50 berbelok 2 candle vs SMA50 4 candle.
- Whipsaw: efek "EMA lebih banyak sinyal palsu" HANYA TERLIHAT LEMAH di data
  ini. Sideways: EMA10 12x vs SMA10 9x. Keseluruhan 200 candle: EMA10
  dipotong harga 31x vs SMA10 33x, dan tingkat sinyal palsu (berbalik dalam
  5 candle) SAMA: 45% vs 45%. Bahkan setelah penurunan tajam momen 2, SMA10
  dipotong 7x vs EMA10 1x — SMA yang lambat tertinggal di atas harga lalu
  dipotong berulang oleh pantulan. Jadi di dataset ini SMA pun bisa whipsaw.
ATURAN (prinsip + bukti di atas):
1. EMA (10/50) untuk ENTRY CEPAT: hanya saat ada gerakan tajam + tren jelas
   (harga di satu sisi MA50 dan MA50 miring searah). Keunggulan EMA yang
   terukur di sini ada di MA50, bukan MA10 — jadi pakai EMA50 sebagai
   pemicu cepat, bukan EMA10 semata.
2. SMA (10/50) untuk KONFIRMASI TREN: tunggu SMA ikut berbelok / harga
   bertahan di satu sisi SMA50. Tapi ingat temuan momen 2: SMA yang
   tertinggal juga bisa dipotong berulang — konfirmasi SMA bukan jaminan
   bebas whipsaw.
3. SIDEWAYS = JANGAN ENTRY DARI POTONGAN MA APA PUN. Di 3 jendela sideways
   harga memotong EMA10 12x dan SMA10 9x — keduanya berisik. Tunggu breakout
   + konfirmasi SMA, atau pindah ke timeframe lebih besar.
4. Ringkas: EMA = pelatuk yang sedikit lebih cepat (terutama periode
   panjang), SMA = konfirmasi yang sama berisiknya di sideways. Keduanya
   butuh filter rezim (MA50) — tanpa itu, keduanya mesin whipsaw di M15.
   Paper only: semua angka dari data historis, bukan rekomendasi trading
   dan bukan janji profit.
""")

print("=== KUIS RESMI (reviewId 39) ===")
print("Q: ETH/USDT M15 sideways, harga berulang kali memotong EMA 20 ke atas-bawah")
print("   dalam satu jam, SMA 20 hampir datar. Keputusan paling tepat?")
print("JAWABAN: [1]")
print("PENALARAN: EMA 20 responsif karena memberi bobot lebih besar pada harga")
print("terbaru, jadi di pasar sideways ia ikut naik-turun mengikuti setiap ayunan")
print("kecil harga dan menghasilkan potongan palsu berulang — efek ini terlihat")
print("lemah tapi searah pada data SOL M15 di atas: di jendela sideways harga")
print("memotong EMA10 12x vs SMA10 9x, dan tingkat sinyal palsu keduanya sama")
print("(45% berbalik dalam 5 candle), jadi klaim buku teks tidak boleh")
print("dibesar-besarkan. Yang justru mengonfirmasi 'tidak ada tren' adalah SMA 20")
print("yang hampir datar: tidak ada arah yang bisa diikuti. Entry di tiap")
print("potongan EMA (opsi 0) berarti membeli puncak ayunan dan menjual lembahnya,")
print("plus leverage (opsi 3) hanya memperbesar kerugian whipsaw. SMA 200")
print("(opsi 2) terlalu lambat untuk scalping M15 dan tidak menyelesaikan")
print("masalah sinyal palsu. Jadi: abaikan sinyal potong EMA di sideways, tunggu")
print("tren jelas atau konfirmasi dari SMA dan timeframe lebih besar. -> opsi [1].")
