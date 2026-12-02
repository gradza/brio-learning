#!/usr/bin/env python3
"""
PUTARAN 3 RESMI — L20 "EMA 9/21 & EMA 50/200 Rezim Pasar" (id 20), reviewId 41
Trading Kripto 2026-11-21 — ETH/USDT H1 (200 candle) + cek D1 (120 candle),
data nyata klines publik Binance. Paper trading, tanpa uang asli, tanpa API key.

Latihan resmi:
 1. Klasifikasi rezim: bullish jika harga > EMA200 dan EMA50 > EMA200;
    bearish jika sebaliknya; sideways/netral jika harga bolak-balik memotong
    EMA200 sementara EMA50 mendatar & berdekatan dengan EMA200.
 2. 4 persilangan EMA 9/21 terakhir: arah, posisi harga vs EMA50/EMA200,
    searah rezim atau melawan.
 3. Simulasi paper trade HANYA persilangan searah rezim, risiko hipotetis
    0,5%/trade, hasil 10 candle berikutnya; bandingkan dengan yang melawan
    rezim; hitung berapa yang whipsaw/gagal.
 4. Kesimpulan 1 paragraf: kapan EMA 9/21 boleh diikuti, kapan diabaikan.
CATATAN JUJUR: D1 hanya 120 candle (< 200) -> EMA 200 D1 adalah aproksimasi
dengan seed close pertama; bobot seed setelah 120 candle masih ~30%.
EMA dihitung sendiri dari close (tanpa library trading), seed = SMA N pertama.
"""
import json
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21"
H1 = f"{BASE}/data/ethusdt_1h.json"
D1 = f"{BASE}/data/ethusdt_1d.json"

def load(path):
    raw = json.load(open(path))
    return [{"t": datetime.fromtimestamp(k[0]/1000, tz=timezone.utc),
             "o": float(k[1]), "h": float(k[2]), "l": float(k[3]),
             "c": float(k[4]), "v": float(k[5])} for k in raw]

def ema(closes, n):
    out = [None]*len(closes)
    k = 2/(n+1)
    if len(closes) < n:
        # APROKSIMASI (jujur): candle < periode -> seed = close pertama,
        # lalu iterasi ke depan. Bobot seed setelah m candle = (1-k)^m.
        prev = closes[0]
        out[0] = prev
        for i in range(1, len(closes)):
            prev = closes[i]*k + prev*(1-k)
            out[i] = prev
        return out
    seed = sum(closes[:n])/n
    out[n-1] = seed
    prev = seed
    for i in range(n, len(closes)):
        prev = closes[i]*k + prev*(1-k)
        out[i] = prev
    return out

def fmt(t): return t.strftime("%Y-%m-%d %H:%M UTC")
def fmt_d(t): return t.strftime("%Y-%m-%d")

def seed_weight(n_period, n_candles):
    return (1 - 2/(n_period+1)) ** n_candles

# ================= H1 =================
rows = load(H1)
closes = [r["c"] for r in rows]
n = len(rows)
E9, E21, E50, E200 = ema(closes, 9), ema(closes, 21), ema(closes, 50), ema(closes, 200)
print(f"Data H1: ETH/USDT, {n} candle, {fmt(rows[0]['t'])} s/d {fmt(rows[-1]['t'])}")
print(f"Close pertama: {closes[0]:.2f} | Close terakhir: {closes[-1]:.2f} | "
      f"perubahan {(closes[-1]/closes[0]-1)*100:+.2f}%")
print(f"Bobot seed EMA200 H1 setelah {n} candle: {seed_weight(200, n):.3f} "
      f"(EMA200 baru 'matang' setelah ~200 candle; di sini EMA200 = nilai candle terakhir saja)")

# EMA200 hanya ada di candle terakhir (n=200) -> rezim H1 hanya bisa dinilai di akhir.
# Untuk klasifikasi rezim sepanjang waktu, pakai EMA50 vs EMA200 tidak mungkin
# sebelum candle 200; jadi rezim dinilai pada titik persilangan memakai EMA50
# vs harga dan posisi harga vs EMA200 di candle terakhir, plus tren EMA50.
print("\n--- Posisi akhir H1 (candle terakhir) ---")
c = closes[-1]
print(f"  Harga {c:.2f} vs EMA9 {E9[-1]:.2f} ({(c/E9[-1]-1)*100:+.2f}%) | "
      f"EMA21 {E21[-1]:.2f} ({(c/E21[-1]-1)*100:+.2f}%)")
print(f"  Harga {c:.2f} vs EMA50 {E50[-1]:.2f} ({(c/E50[-1]-1)*100:+.2f}%) | "
      f"EMA200* {E200[-1]:.2f} ({(c/E200[-1]-1)*100:+.2f}%)")
print(f"  EMA50 {E50[-1]:.2f} vs EMA200* {E200[-1]:.2f}: "
      f"{'EMA50 DI ATAS EMA200' if E50[-1] > E200[-1] else 'EMA50 DI BAWAH EMA200'}")
print(f"  Susunan: EMA9 {E9[-1]:.2f} {'<' if E9[-1]<E21[-1] else '>'} EMA21 {E21[-1]:.2f} "
      f"{'<' if E21[-1]<E50[-1] else '>'} EMA50 {E50[-1]:.2f} "
      f"{'<' if E50[-1]<E200[-1] else '>'} EMA200* {E200[-1]:.2f}")

# Rezim akhir menurut definisi latihan (memakai EMA200* candle terakhir):
if c > E200[-1] and E50[-1] > E200[-1]:
    rezim_akhir = "BULLISH"
elif c < E200[-1] and E50[-1] < E200[-1]:
    rezim_akhir = "BEARISH"
else:
    rezim_akhir = "SIDEWAYS/NETRAL (campuran)"
print(f"  REZIM AKHIR H1 (definisi latihan): {rezim_akhir}")

# Rezim historis: karena EMA200 baru ada di candle terakhir, pakai proksi yang
# jujur & terukur: harga vs EMA50 + slope EMA50 (tren menengah) per segmen.
# Untuk tiap persilangan, rezim dinilai dari posisi harga vs EMA50 saat itu
# (di atas = bias bullish, di bawah = bias bearish) + arah EMA50.
print("\n--- Rezim historis (proksi terukur: harga vs EMA50 + slope EMA50 10 candle) ---")
for a, b, label in [(50, 100, "candle 50-100"), (100, 150, "candle 100-150"), (150, 200, "candle 150-200")]:
    above = sum(1 for j in range(a, b) if closes[j] > E50[j])
    slope = (E50[b-1]-E50[a])/E50[a]*100
    print(f"  {label}: harga di atas EMA50 {above}/{b-a} candle | slope EMA50 {slope:+.2f}% "
          f"-> {'bias BULLISH' if above > (b-a)/2 and slope > 0 else 'bias BEARISH' if above < (b-a)/2 and slope < 0 else 'NETRAL/CAMPURAN'}")

# ================= Persilangan EMA 9/21 =================
crosses = []
prev = None
for j in range(21, n):
    s = 1 if E9[j] > E21[j] else -1
    if prev is not None and s != prev:
        crosses.append((j, "GOLDEN (9 ke atas 21)" if s > 0 else "DEATH (9 ke bawah 21)", s))
    prev = s
print(f"\n--- Persilangan EMA 9/21 H1: total {len(crosses)} ---")
for j, label, s in crosses:
    print(f"  {fmt(rows[j]['t'])} | {label} | close {closes[j]:.2f} | "
          f"EMA9 {E9[j]:.2f} EMA21 {E21[j]:.2f} EMA50 {E50[j]:.2f}")

last4 = crosses[-4:]
print("\n=== 4 PERSILANGAN EMA 9/21 TERAKHIR (detail + simulasi paper 10 candle) ===")
def regime_at(j):
    """Rezim (proksi) pada candle j: bullish jika harga>EMA50 & EMA50 naik,
    bearish jika harga<EMA50 & EMA50 turun, else netral."""
    slope = (E50[j]-E50[max(0, j-10)])/E50[max(0, j-10)]*100
    if closes[j] > E50[j] and slope > 0: return "BULLISH"
    if closes[j] < E50[j] and slope < 0: return "BEARISH"
    return "NETRAL"

results = {"searah": [], "melawan": [], "netral": []}
for j, label, s in last4:
    rg = regime_at(j)
    searah = (rg == "BULLISH" and s > 0) or (rg == "BEARISH" and s < 0)
    kat = "SEARAH REZIM" if searah else ("MELAWAN REZIM" if rg != "NETRAL" else "REZIM NETRAL")
    pos50 = "di atas EMA50" if closes[j] > E50[j] else "di bawah EMA50"
    pos200 = "di atas EMA200*" if E200[-1] is not None and j == n-1 else "EMA200* belum ada (baru di candle terakhir)"
    # hasil 10 candle berikut (atau sisa candle jika kurang)
    k = min(10, n-1-j)
    ret = (closes[j+k]/closes[j]-1)*100 if k > 0 else None
    # arah trade searah cross: long jika golden, short jika death
    trade_ret = ret * s if ret is not None else None
    # whipsaw: EMA9/21 berbalik arah dalam 10 candle berikut?
    whipsaw = any((1 if E9[t] > E21[t] else -1) != s for t in range(j+1, min(n, j+11)))
    # excursion: max adverse move dalam 10 candle (lawan arah trade)
    worst = None
    if k > 0:
        adverse = [((closes[t]/closes[j]-1)*100)*(-s) for t in range(j+1, j+k+1)]
        worst = max(adverse)
    key = "searah" if searah else ("melawan" if rg != "NETRAL" else "netral")
    results[key].append((j, label, trade_ret, whipsaw))
    print(f"\n{fmt(rows[j]['t'])} | {label}")
    print(f"  Harga {closes[j]:.2f} {pos50} (EMA50 {E50[j]:.2f}) | {pos200}")
    print(f"  Rezim (proksi harga vs EMA50 + slope): {rg} -> {kat}")
    print(f"  Paper trade searah cross, risiko hipotetis 0,5%/trade, {k} candle berikut:")
    print(f"    Return searah cross: {trade_ret:+.2f}% | adverse excursion maks: {worst:+.2f}% "
          f"| {'WHIPSAW (EMA9/21 berbalik <10 candle)' if whipsaw else 'tidak berbalik dalam 10 candle'}")
    print(f"    -> {'MENANG (lanjut searah)' if trade_ret is not None and trade_ret > 0 else 'GAGAL (berbalik/melawan)'}")

# Bandingkan semua persilangan (bukan hanya 4 terakhir) untuk statistik yang lebih kokoh
print("\n--- Statistik SEMUA persilangan EMA 9/21 (hasil 10 candle berikut) ---")
for kat in ["searah", "melawan", "netral"]:
    tot = win = whip = 0
    for j, label, s in crosses:
        rg = regime_at(j)
        searah = (rg == "BULLISH" and s > 0) or (rg == "BEARISH" and s < 0)
        k2 = "searah" if searah else ("melawan" if rg != "NETRAL" else "netral")
        if k2 != kat or j+10 >= n: continue
        tot += 1
        tr = (closes[j+10]/closes[j]-1)*100 * s
        if tr > 0: win += 1
        if any((1 if E9[t] > E21[t] else -1) != s for t in range(j+1, j+11)): whip += 1
    if tot:
        print(f"  {kat.upper()}: {tot} cross | menang {win}/{tot} ({win/tot*100:.0f}%) | "
              f"whipsaw {whip}/{tot} ({whip/tot*100:.0f}%)")

# ================= Cek D1 =================
d1 = load(D1)
dc = [r["c"] for r in d1]
D9, D21, D50, D200 = ema(dc, 9), ema(dc, 21), ema(dc, 50), ema(dc, 200)
print("\n=== CEK D1 (konfirmasi rezim) ===")
print(f"Data D1: ETH/USDT, {len(d1)} candle, {fmt_d(d1[0]['t'])} s/d {fmt_d(d1[-1]['t'])}")
print(f"Close pertama {dc[0]:.2f} | terakhir {dc[-1]:.2f} ({(dc[-1]/dc[0]-1)*100:+.2f}%)")
print(f"BATAS JUJUR: hanya 120 candle < 200 -> EMA200 D1 adalah APROKSIMASI.")
print(f"  Bobot seed (close pertama) pada EMA200 setelah 120 candle: "
      f"{seed_weight(200, 120):.2f} (~30%) — garis ini masih ~30% mencerminkan harga awal,")
print(f"  bukan rezim murni. Dipakai hanya sebagai konfirmasi kasar, bukan penentu.")
print(f"  (Catatan: EMA200 D1* {D200[-1]:.2f} | EMA50 D1 {D50[-1]:.2f} | harga {dc[-1]:.2f}")
print(f"  Harga D1 {'DI ATAS' if dc[-1] > D200[-1] else 'DI BAWAH'} EMA200* "
      f"({(dc[-1]/D200[-1]-1)*100:+.2f}%) | EMA50 {'DI ATAS' if D50[-1] > D200[-1] else 'DI BAWAH'} EMA200*")
print(f"  -> Konfirmasi D1: {'mendukung bias BULLISH (harga & EMA50 di atas EMA200*)' if dc[-1] > D200[-1] and D50[-1] > D200[-1] else 'TIDAK mendukung bullish penuh — hati-hati'}")
print(f"  (Catatan: EMA9/21 D1: EMA9 {D9[-1]:.2f} vs EMA21 {D21[-1]:.2f} -> "
      f"{'golden (9>21)' if D9[-1] > D21[-1] else 'death (9<21)'})")

print("""
=== KESIMPULAN (satu paragraf — JUJUR TERHADAP DATA) ===
Prinsipnya: EMA 9/21 boleh diikuti hanya saat persilangannya searah rezim
EMA 50/200 — harga dan EMA 50 berada di sisi yang sama dengan EMA 200 dan
EMA 50 miring searah — karena cross cepat tanpa dukungan rezim hanyalah
noise momentum; tetapi data ETH H1 ini TIDAK membuktikan prinsip itu secara
kuat: dari hanya 10 persilangan, yang searah rezim menang 1/4 (25%,
whipsaw 50%) vs yang melawan 1/3 (33%, whipsaw 67%) — sampel terlalu kecil
dan selisihnya tidak meyakinkan, dan rezim selama periode ini praktis
bearish terus (harga jatuh -20,2%, EMA 50 di bawah EMA 200 di akhir, D1
juga bearish dengan harga -25,6% di bawah EMA 200*), sehingga yang teramati
jelas hanyalah: dua golden cross di rezim netral (18 Nov 07:00 dan 19 Nov
05:00) sama-sama GAGAL (-2,68% dan -1,01% dalam 10 candle), sementara death
cross searah rezim 18 Nov 11:00 menang +2,02% tanpa whipsaw. Jadi: ikuti
EMA 9/21 hanya searah rezim, abaikan saat rezim netral/sideways atau EMA 50
mendatar dan berdekatan dengan EMA 200, dan ingat batas data ini — EMA 200
H1 baru ada di candle terakhir (200 candle) sehingga rezim saat cross
dinilai lewat proksi EMA 50, dan EMA 200 D1 hanya aproksimasi (120 candle,
bobot seed ~30%). Paper only: simulasi historis, bukan janji profit.
""")

print("=== KUIS RESMI (reviewId 41) ===")
print("Q: ETH H1, harga di atas EMA200 & EMA50 di atas EMA200, tapi EMA9 baru")
print("   memotong ke bawah EMA21; D1 harga juga masih di atas EMA200.")
print("   Interpretasi & langkah paling tepat untuk trader tren pendek?")
print("JAWABAN: [1]")
print("PENALARAN: Rezim ditentukan EMA 50/200 (lambat, struktural), sedangkan")
print("EMA 9/21 (cepat) hanya mengukur momentum jangka pendek. Harga di atas")
print("EMA 200 di H1 dan D1 + EMA 50 di atas EMA 200 = rezim bullish di dua")
print("timeframe; satu death cross 9/21 di dalamnya adalah koreksi/kelemahan")
print("momentum jangka pendek, bukan reversal jangka panjang. Data ETH H1 di")
print("atas memberi petunjuk searah (cross melawan rezim whipsaw 2/3 vs searah")
print("2/4; dua golden cross di rezim netral sama-sama gagal), tapi sampelnya")
print("hanya 10 cross sehingga ini petunjuk lemah, bukan bukti — jawaban tetap")
print("berdiri di atas prinsip rezim, bukan di atas statistik kecil itu. Opsi 0")
print("salah karena reversal tidak bisa dipastikan dari satu cross cepat; opsi 2")
print("salah karena EMA 9/21 tidak lebih akurat dari EMA 50/200, hanya lebih")
print("cepat (dan lebih berisik); opsi 3 salah karena membeli agresif tanpa")
print("menunggu EMA 9/21 pulih berarti entry melawan momentum pendek yang")
print("sedang melemah. Langkah tepat: tunggu konfirmasi, jangan melawan EMA 200,")
print("hanya pertimbangkan long saat EMA 9 kembali memotong ke atas EMA 21.")
print("-> opsi [1].")
