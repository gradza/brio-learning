# -*- coding: utf-8 -*-
"""
PUTARAN 2 RESMI (server Space) - Trading Kripto 2026-11-21
L20 "EMA 9/21 & EMA 50/200 Rezim Pasar" (id 20) | track: Indikator & Volume | reviewId 21
Latihan resmi: mode paper trading, chart ETH/USDT H1 dan D1 dengan EMA 9, 21, 50, 200.
  Bandingkan rezim di kedua timeframe (posisi harga vs EMA 200, susunan EMA 50/200),
  cari 2 persilangan EMA 9/21 searah rezim EMA 200 + 2 yang melawan; untuk tiap
  persilangan catat arah, posisi harga vs EMA 50, dan hasil 8 candle berikutnya.
  Simulasikan HANYA 3 paper trade searah EMA 200 di H1 (abaikan sinyal melawan rezim),
  masing-masing risiko 0,5% dari modal simulasi Rp10.000.000, SL di bawah/atas EMA 21,
  target rasio risiko:imbalan 1:2. Hitung hasil ketiganya + kesimpulan 3 kalimat.
Kuis resmi: SOL/USDT di bawah EMA 200, EMA 50 di bawah EMA 200 miring ke bawah,
  lalu EMA 9 memotong EMA 21 ke atas.

DATA NYATA: ../../data/ethusdt_1h.json (200 candle) + ethusdt_1d.json (120 candle),
  klines publik Binance. HITUNG SENDIRI dari close, tanpa library trading.
BATAS JUJUR: file D1 hanya 120 candle (< 200) -> EMA 200 D1 adalah APROKSIMASI
  dengan seed close pertama; bobot seed yang tersisa setelah n candle =
  (1 - 2/201)^n. Setelah 120 candle bobot seed masih ~30% -> nilai EMA 200 D1
  (dan persilangan EMA 50/200 di awal periode) TIDAK BOLEH dibaca sebagai rezim
  yang presisi. Hal yang sama berlaku untuk EMA 200 H1 di awal periode.
Paper saja: tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.
Asumsi simulasi (dinyatakan eksplisit): modal Rp10.000.000; risiko 0,5% = Rp50.000
  per trade; kurs Rp16.000/USD -> risiko USD 3,125 per trade.
"""
import json, os
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_H1 = os.path.join(BASE, "..", "data", "ethusdt_1h.json")
DATA_D1 = os.path.join(BASE, "..", "data", "ethusdt_1d.json")
OUT = os.path.join(BASE, "review2_space_hasil.txt")
KURS = 16000.0
MODAL_RP = 10_000_000.0
RISIKO_RP = MODAL_RP * 0.005
RISIKO_USD = RISIKO_RP / KURS

def load(path):
    k = json.load(open(path))
    t = [datetime.fromtimestamp(r[0] / 1000, tz=timezone.utc) for r in k]
    c = [float(r[4]) for r in k]
    h = [float(r[2]) for r in k]
    l = [float(r[3]) for r in k]
    return t, c, h, l

def ema(c, n):
    k = 2.0 / (n + 1); prev = c[0]; out = []
    for x in c:
        prev = x * k + prev * (1 - k); out.append(prev)
    return out

def seed_weight(n, period=200):
    return (1 - 2.0 / (period + 1)) ** n

def crosses(a, b):
    res = []
    for i in range(1, len(a)):
        if a[i - 1] <= b[i - 1] and a[i] > b[i]: res.append((i, "GOLDEN"))
        if a[i - 1] >= b[i - 1] and a[i] < b[i]: res.append((i, "DEATH"))
    return res

def fmt_ts(t): return t.strftime("%Y-%m-%d %H:%M UTC")

def simulate_trade(t, c, h, l, entry_i, side, sl, tp):
    for j in range(entry_i + 1, len(c)):
        if side == "long":
            if l[j] <= sl: return "SL", sl, j
            if h[j] >= tp: return "TP", tp, j
        else:
            if h[j] >= sl: return "SL", sl, j
            if l[j] <= tp: return "TP", tp, j
    return "OPEN", c[-1], len(c) - 1

t1, c1, h1, l1 = load(DATA_H1)
td, cd, hd, ld = load(DATA_D1)
e9_1, e21_1, e50_1, e200_1 = ema(c1, 9), ema(c1, 21), ema(c1, 50), ema(c1, 200)
e9_d, e21_d, e50_d, e200_d = ema(cd, 9), ema(cd, 21), ema(cd, 50), ema(cd, 200)

L = []
def w(s=""): L.append(s)

w("=" * 78)
w("PUTARAN 2 RESMI — L20 EMA 9/21 & EMA 50/200 Rezim Pasar (id 20, reviewId 21)")
w("Trading Kripto 2026-11-21 | ETH/USDT H1 + D1 | paper trading, tanpa uang asli")
w("=" * 78)
w("Data H1: %d candle, %s s/d %s" % (len(c1), fmt_ts(t1[0]), fmt_ts(t1[-1])))
w("Data D1: %d candle, %s s/d %s" % (len(cd), td[0].strftime("%Y-%m-%d"), td[-1].strftime("%Y-%m-%d")))
w("BATAS JUJUR: D1 hanya 120 candle (< 200). EMA 200 D1 = aproksimasi seed close")
w("pertama; bobot seed tersisa setelah 120 candle = %.0f%%, setelah 20 candle = %.0f%%."
  % (100 * seed_weight(120), 100 * seed_weight(20)))
w("Persilangan EMA 50/200 D1 di awal periode (Jul-Agu) TIDAK BOLEH dibaca sebagai")
w("sinyal rezim yang presisi. EMA 200 H1 di candle ke-50 pun masih menyimpan %.0f%%"
  % (100 * seed_weight(50)))
w("bobot seed; klasifikasi rezim di bawah ini mengandalkan jarak harga ke EMA 200")
w("yang besar (ratusan USDT), bukan selisih tipis.")

w("")
w("--- Rezim H1 vs D1 (candle terakhir tiap timeframe) ---")
def regime(t, c, e9, e21, e50, e200, label):
    i = len(c) - 1
    w("%s (terakhir %s):" % (label, fmt_ts(t[i]) if "H1" in label else t[i].strftime("%Y-%m-%d")))
    w("  Close %.2f | EMA 9 %.2f | EMA 21 %.2f | EMA 50 %.2f | EMA 200 %.2f"
      % (c[i], e9[i], e21[i], e50[i], e200[i]))
    w("  Harga %s EMA 200 (deviasi %+.2f%%) | Harga %s EMA 50"
      % ("DI BAWAH" if c[i] < e200[i] else "DI ATAS", 100 * (c[i] - e200[i]) / e200[i],
         "DI BAWAH" if c[i] < e50[i] else "DI ATAS"))
    sus = sorted([(e200[i], "EMA 200"), (e50[i], "EMA 50"), (e21[i], "EMA 21"), (e9[i], "EMA 9")],
                 reverse=True)
    w("  Susunan EMA atas->bawah: " + " > ".join(s[1] for s in sus))
    w("  EMA 50 %s EMA 200 (%+.2f%%) -> rezim %s"
      % ("DI BAWAH" if e50[i] < e200[i] else "DI ATAS",
         100 * (e50[i] - e200[i]) / e200[i],
         "BEARISH (death-cross alignment)" if e50[i] < e200[i] else "BULLISH"))
    below = sum(1 for j in range(len(c)) if c[j] < e200[j])
    consec = 0
    for j in range(len(c) - 1, -1, -1):
        if c[j] < e200[j]: consec += 1
        else: break
    w("  Harga di bawah EMA 200: %d/%d candle (%.0f%%); %d candle terakhir berturut-turut di bawah"
      % (below, len(c), 100 * below / len(c), consec))
regime(t1, c1, e9_1, e21_1, e50_1, e200_1, "H1")
regime(td, cd, e9_d, e21_d, e50_d, e200_d, "D1")
xc50_d = crosses(e50_d, e200_d)
w("  Persilangan EMA 50/200 D1: " + ", ".join(
    "%s %s" % (td[i].strftime("%Y-%m-%d"), d) for i, d in xc50_d))
w("  -> EMA 50/200 D1 DEATH cross tepat di candle terakhir (2026-11-21): rezim D1")
w("     resmi berbalik bearish, TAPI ingat ini dihitung dari EMA 200 aproksimasi.")
w("KESIMPULAN REZIM: H1 dan D1 SEPAKAT bearish di akhir periode — harga di bawah")
w("EMA 200 di kedua timeframe, susunan EMA terbalik (200 > 50 > 21 > 9), EMA 50")
w("di bawah EMA 200. Tidak ada divergensi rezim antar timeframe di akhir periode;")
w("yang berbeda hanya skala: D1 jatuh dari puncak 2776,19 (21 Sep 2026) ke 1609,07,")
w("H1 jatuh dari 2016,63 ke 1609,23 dalam 8 hari terakhir.")

# ---- 2 searah + 2 melawan (H1, setelah candle ke-50) ----
w("")
w("--- Persilangan EMA 9/21 di H1 (setelah candle ke-50, lewat pemanasan) ---")
allx = [(i, d) for i, d in crosses(e9_1, e21_1) if i >= 50]
def searah(i, d):
    return (d == "GOLDEN" and c1[i] > e200_1[i]) or (d == "DEATH" and c1[i] < e200_1[i])
aligned = [x for x in allx if searah(*x)]
against = [x for x in allx if not searah(*x)]
w("Total: %d persilangan | searah rezim EMA 200: %d | melawan rezim: %d"
  % (len(allx), len(aligned), len(against)))
def show_examples(picks, label):
    w("  %s:" % label)
    for i, d in picks:
        r8 = 100 * (c1[i + 8] - c1[i]) / c1[i] if i + 8 < len(c1) else float("nan")
        hi8 = max(h1[i + 1:i + 9]); lo8 = min(l1[i + 1:i + 9])
        w("   %s %s | close %.2f | harga %s EMA 50 (%.2f) | 8 candle berikut: %+.2f%%"
          " (high %.2f / low %.2f)"
          % (fmt_ts(t1[i]), d, c1[i],
             "DI ATAS" if c1[i] > e50_1[i] else "DI BAWAH", e50_1[i], r8, hi8, lo8))
show_examples(aligned[:2], "2 contoh SEARAH rezim (DEATH saat harga di bawah EMA 200)")
show_examples(against[:2], "2 contoh MELAWAN rezim (GOLDEN saat harga di bawah EMA 200)")
# statistik 8 candle
def stats(picks):
    ok = 0; rets = []
    for i, d in picks:
        if i + 8 >= len(c1): continue
        r = 100 * (c1[i + 8] - c1[i]) / c1[i]
        rets.append(r)
        lanjut = (d == "GOLDEN" and r > 0) or (d == "DEATH" and r < 0)
        ok += 1 if lanjut else 0
    return ok, len(rets), (sum(rets) / len(rets) if rets else 0)
oa, na, ra = stats(aligned)
og, ng, rg = stats(against)
w("  Statistik 8 candle berikut: SEARAH %d/%d lanjut searah (rata-rata %+.2f%%) |"
  % (oa, na, ra))
w("  MELAWAN %d/%d lanjut searah (rata-rata %+.2f%%) — sinyal melawan rezim hampir"
  % (og, ng, rg))
w("  selalu gagal; bahkan yang 'lanjut' pun naiknya < +1% (noise).")
w("")
w("--- Persilangan EMA 9/21 di D1 (dengan catatan warm-up) ---")
for i, d in crosses(e9_d, e21_d):
    sr = searah_d = (d == "GOLDEN" and cd[i] > e200_d[i]) or (d == "DEATH" and cd[i] < e200_d[i])
    r8 = 100 * (cd[i + 8] - cd[i]) / cd[i] if i + 8 < len(cd) else float("nan")
    w("  %s %s | close %.2f | harga %s EMA 50 | %s rezim EMA 200 | 8 candle: %+.2f%%"
      " | bobot seed EMA 200 saat itu %.0f%%"
      % (td[i].strftime("%Y-%m-%d"), d, cd[i],
         "DI ATAS" if cd[i] > e50_d[i] else "DI BAWAH",
         "SEARAH" if sr else "MELAWAN", r8, 100 * seed_weight(i)))
w("  Catatan: 4 dari 5 cross D1 terjadi saat bobot seed EMA 200 masih > 60%")
w("  (Agustus, candle ke-~10-25) -> klasifikasi 'searah/melawan' di sana lemah.")
w("  Yang kokoh: DEATH 2026-10-09 (bobot seed ~47%, harga di atas EMA 200 =")
w("  melawan rezim naik saat itu) dan rezim akhir: harga di bawah semua EMA.")

# ---- 3 paper trade searah EMA 200 (H1) ----
w("")
w("--- 3 simulasi paper trade SEARAH EMA 200 di H1 (sinyal melawan rezim DIABAIKAN) ---")
w("Modal Rp10.000.000 | risiko 0,5%% = Rp50.000 ~ USD %.3f per trade | SL di atas EMA 21"
  % RISIKO_USD)
w("untuk SHORT | target 1:2 (jarak TP = 2x jarak SL) | entry di close candle cross.")
deaths = [x for x in aligned if x[1] == "DEATH"]
picks = deaths[0::2][:3]   # sebar: ambil tiap death ke-2 supaya tidak berurutan rapat
total_pnl = 0.0
for k, (i, d) in enumerate(picks, 1):
    entry = c1[i]; sl = e21_1[i]; risk = sl - entry; tp = entry - 2 * risk
    size = RISIKO_USD / risk
    hasil, keluar, ji = simulate_trade(t1, c1, h1, l1, i, "short", sl, tp)
    pnl = (entry - keluar) * size
    total_pnl += pnl
    w("TRADE %d — SHORT %s" % (k, fmt_ts(t1[i])))
    w("  Sinyal: DEATH cross EMA 9/21 | close %.2f | harga < EMA 200 (%.2f) dan < EMA 50 (%.2f)"
      % (entry, e200_1[i], e50_1[i]))
    w("  Alasan: searah rezim bearish H1 (dan D1); abaikan golden cross di sekitarnya.")
    w("  SL di atas EMA 21: %.2f | risiko %.2f USDT | TP 1:2 di %.2f | ukuran %.4f ETH"
      % (sl, risk, tp, size))
    w("  Hasil: %s di %s (%.2f)" % (hasil, fmt_ts(t1[ji]), keluar))
    w("  P/L: %+.2f USDT = Rp%s" % (pnl, f"{pnl * KURS:+,.0f}"))
w("TOTAL 3 trade: %+.2f USDT = Rp%s (dari risiko total maks Rp150.000)"
  % (total_pnl, f"{total_pnl * KURS:+,.0f}"))
w("Catatan jujur: SL di EMA 21 itu KETAT — EMA 21 hanya ~1% di atas entry saat")
w("pasar berosilasi, sehingga 2 dari 3 trade kena SL lebih dulu walau arah")
w("besarnya benar (harga akhirnya jatuh ke 1602). Searah rezim menaikkan peluang")
w("arah, tapi tidak menebus SL yang terlalu rapat; perlu buffer / konfirmasi candle.")

w("")
w("--- Kesimpulan (3 kalimat) ---")
w("1) Persilangan EMA 9/21 boleh diikuti hanya bila searah rezim EMA 200 — di periode")
w("   ini berarti DEATH cross saat harga di bawah EMA 200 (dan EMA 50), karena 8")
w("   candle sesudah sinyal searah mayoritas lanjut searah, sementara sinyal yang")
w("   melawan rezim hampir selalu gagal (golden cross di bawah EMA 200 naik < 1%).")
w("2) Persilangan yang melawan rezim harus diabaikan sebagai sinyal entry — ia hanya")
w("   pantulan jangka pendek di dalam tren besar, dan H1+D1 yang sama-sama bearish")
w("   di akhir periode menegaskan tidak ada alasan mencari long agresif.")
w("3) Searah rezim saja tidak cukup: SL tepat di EMA 21 terlalu rapat saat harga")
w("   berosilasi, jadi entry searah tetap butuh SL dengan buffer atau konfirmasi")
w("   candle penutup — buktinya 2 dari 3 simulasi searah ini kena SL duluan walau")
w("   arah besarnya benar, sehingga total ketiganya impas (Rp+0).")

w("")
w("--- Kuis resmi (reviewId 21) ---")
w("Soal: Harga SOL/USDT berada di bawah EMA 200, EMA 50 juga di bawah EMA 200 dan")
w("miring ke bawah, lalu EMA 9 memotong EMA 21 ke atas. Interpretasi dan tindakan")
w("paling tepat menurut konsep EMA 9/21 vs EMA 50/200?")
w("JAWABAN: [1]")
w("Penalaran: EMA 50/200 menentukan rezim — harga di bawah EMA 200 + EMA 50 di")
w("bawah EMA 200 dan miring ke bawah = rezim bearish besar yang jelas. EMA 9/21")
w("hanya membaca momentum jangka pendek; golden cross-nya di sini MELAWAN rezim,")
w("persis seperti 5 golden cross ETH H1 di atas yang terjadi di bawah EMA 200 dan")
w("8 candle sesudahnya mayoritas gagal lanjut naik (3 turun, 2 naik < 1%). Jadi")
w("itu hanya pantulan jangka pendek, bukan pembalikan tren: perlakukan sebagai")
w("pantulan, tunggu harga kembali di atas EMA 50/200 atau hindari long agresif.")
w("Opsi 0 salah: 'tren pendek berbalik' tidak sama dengan sinyal beli kuat bila")
w("rezim besar masih bearish. Opsi 2 salah: satu cross pendek tidak membatalkan")
w("EMA 200. Opsi 3 salah: EMA 9 naik tidak berarti harga akan turun — itu")
w("membalik logika cross (golden = momentum naik, bukan sinyal short).")

report = "\n".join(L)
print(report)
open(OUT, "w").write(report + "\n")
print("\n[tersimpan: %s]" % OUT)
