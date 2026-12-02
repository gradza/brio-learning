# -*- coding: utf-8 -*-
"""
PUTARAN 2 RESMI (server Space) - Trading Kripto 2026-11-21
L12 "Moving Average: SMA vs EMA" (id 12) | track: Indikator & Volume | reviewId 19
Latihan resmi: ETH/USDT H1 mode paper trading, tampilkan EMA 9, EMA 21, SMA 50, SMA 200.
  Cari 3 momen harga berbalik tajam + 2 momen sideways; ukur berapa candle lebih cepat
  EMA 9/21 berbalik arah dibanding SMA 50; kapan EMA memberi sinyal palsu (whipsaw).
  Bandingkan arah SMA 200 (filter tren besar) dengan sinyal cepat EMA; kesimpulan kapan
  EMA cocok untuk entry cepat dan kapan SMA lebih aman untuk konfirmasi.
  Simulasikan 2 rencana entry paper trading, risiko 0,5% per simulasi.
Kuis resmi: ETH/USDT 15m sideways, harga bolak-balik memotong EMA 20, SMA 50 datar.

DATA NYATA: ../../data/ethusdt_1h.json (klines publik Binance, 200 candle H1)
HITUNG SENDIRI dari close, tanpa library trading (stdlib saja).
EMA di-seed close pertama (bukan SMA-n) supaya EMA 200 tersedia sepanjang periode;
  konsekuensinya EMA 200 masih menyimpan bobot seed (1-2/201)^n: ~82% di candle
  ke-20, ~61% di candle ke-50, ~14% di candle ke-200. Persilangan di 12 Nov malam
  JANGAN dibaca sebagai sinyal rezim; klasifikasi rezim mengandalkan jarak harga
  ke EMA 200 yang besar (ratusan USDT), bukan selisih tipis.
SMA 200 H1 hanya terdefinisi di candle terakhir (data cuma 200 candle) -> nilai tunggal.
Paper saja: tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.
Asumsi simulasi (dinyatakan eksplisit): modal Rp10.000.000; risiko 0,5% = Rp50.000
  per simulasi; kurs Rp16.000/USD -> risiko USD 3,125 per simulasi.
"""
import json, os
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "..", "data", "ethusdt_1h.json")
OUT  = os.path.join(BASE, "review2_space_hasil.txt")
KURS = 16000.0
MODAL_RP = 10_000_000.0
RISIKO_RP = MODAL_RP * 0.005          # Rp50.000
RISIKO_USD = RISIKO_RP / KURS         # USD 3,125

def load(path):
    k = json.load(open(path))
    t = [datetime.fromtimestamp(r[0] / 1000, tz=timezone.utc) for r in k]
    c = [float(r[4]) for r in k]
    h = [float(r[2]) for r in k]
    l = [float(r[3]) for r in k]
    return t, c, h, l

def sma(c, n):
    out = [None] * len(c); s = 0.0
    for i, x in enumerate(c):
        s += x
        if i >= n: s -= c[i - n]
        if i >= n - 1: out[i] = s / n
    return out

def ema(c, n):
    k = 2.0 / (n + 1); prev = c[0]; out = []
    for x in c:
        prev = x * k + prev * (1 - k); out.append(prev)
    return out

def fmt_ts(t): return t.strftime("%Y-%m-%d %H:%M UTC")

def slope_turn_lag(ma, pivot_i, direction, max_search=20):
    """Candle ke berapa setelah pivot kemiringan MA berbalik ke `direction`
    (+1 naik / -1 turun). 0 = sudah berbalik pada pivot. None = tak berbalik."""
    if ma[pivot_i] is None: return None, "MA belum terbentuk"
    if pivot_i + 1 >= len(ma): return None, "data habis"
    s0 = ma[pivot_i] - ma[pivot_i - 1]
    if s0 * direction > 0:
        return 0, "sudah berbalik pada candle pivot"
    for j in range(pivot_i + 1, min(len(ma), pivot_i + max_search + 1)):
        if ma[j] is None or ma[j - 1] is None: continue
        if (ma[j] - ma[j - 1]) * direction > 0:
            return j - pivot_i, "berbalik %d candle setelah pivot" % (j - pivot_i)
    return None, "tidak berbalik dalam %d candle" % max_search

def count_crossings(c, ma, a, b):
    """Jumlah harga memotong MA di dalam window candle [a, b] (inklusif)."""
    n = 0; ev = []
    for i in range(max(a, 1), min(b, len(c) - 1) + 1):
        if ma[i] is None or ma[i - 1] is None: continue
        d0 = c[i - 1] - ma[i - 1]; d1 = c[i] - ma[i]
        if d0 == 0 or d1 == 0 or (d0 > 0) != (d1 > 0):
            n += 1; ev.append(i)
    return n, ev

def simulate_trade(t, c, h, l, entry_i, side, sl, tp):
    """Walk-forward: candle demi candle setelah entry. side 'long'/'short'.
    Return (hasil, harga_keluar, idx_keluar, keterangan)."""
    for j in range(entry_i + 1, len(c)):
        if side == "long":
            if l[j] <= sl: return "SL", sl, j, "stop loss kena di candle %s (low %.2f)" % (fmt_ts(t[j]), l[j])
            if h[j] >= tp: return "TP", tp, j, "target kena di candle %s (high %.2f)" % (fmt_ts(t[j]), h[j])
        else:
            if h[j] >= sl: return "SL", sl, j, "stop loss kena di candle %s (high %.2f)" % (fmt_ts(t[j]), h[j])
            if l[j] <= tp: return "TP", tp, j, "target kena di candle %s (low %.2f)" % (fmt_ts(t[j]), l[j])
    return "OPEN", c[-1], len(c) - 1, "belum kena SL/TP sampai candle terakhir (MTM di close terakhir)"

t, c, h, l = load(DATA)
n = len(c)
e9, e21, e200 = ema(c, 9), ema(c, 21), ema(c, 200)
s50, s200 = sma(c, 50), sma(c, 200)

L = []
def w(s=""):
    L.append(s)

w("=" * 78)
w("PUTARAN 2 RESMI — L12 Moving Average: SMA vs EMA (id 12, reviewId 19)")
w("Trading Kripto 2026-11-21 | ETH/USDT H1 | paper trading, tanpa uang asli")
w("=" * 78)
w("Data: %d candle H1, %s s/d %s" % (n, fmt_ts(t[0]), fmt_ts(t[-1])))
w("Close pertama %.2f | close terakhir %.2f | perubahan %+.2f%%"
  % (c[0], c[-1], 100 * (c[-1] - c[0]) / c[0]))
w("")
w("--- Nilai akhir (candle terakhir %s) ---" % fmt_ts(t[-1]))
w("EMA 9   : %.2f" % e9[-1])
w("EMA 21  : %.2f" % e21[-1])
w("SMA 50  : %.2f" % s50[-1])
w("EMA 200 : %.2f  (seed close pertama; bobot seed tersisa ~14%% di candle ke-200)" % e200[-1])
w("SMA 200 : %.2f  (HANYA tersedia di candle terakhir: data cuma 200 candle)" % s200[-1])
w("Close %.2f berada DI BAWAH semua MA -> tren besar H1: TURUN" % c[-1])
w("Harga di bawah EMA 200 pada %d/%d candle (%.0f%%)"
  % (sum(1 for i in range(n) if c[i] < e200[i]), n,
     100 * sum(1 for i in range(n) if c[i] < e200[i]) / n))
w("Kemiringan EMA 200 (10 candle terakhir): %+.2f%% -> mengarah ke BAWAH"
  % (100 * (e200[-1] - e200[-11]) / e200[-11]))

# ---- 3 momen pembalikan tajam ----
w("")
w("--- 3 momen harga berbalik tajam (pivot high/low, swing >= 2% vs pivot sblm) ---")
piv = []
for i in range(3, n - 3):
    if c[i] == max(c[i - 3:i + 4]): piv.append((i, "HIGH"))
    if c[i] == min(c[i - 3:i + 4]): piv.append((i, "LOW"))
ranked = []
prev = None
for i, kind in piv:
    if prev is not None:
        swing = 100 * (c[i] - c[prev[0]]) / c[prev[0]]
        if abs(swing) >= 2.0 and i >= 50 and i <= n - 16:
            ranked.append((abs(swing), i, kind, swing))
    prev = (i, kind)
ranked.sort(reverse=True)
top3 = ranked[:3]
top3.sort(key=lambda r: r[1])
for _, i, kind, swing in top3:
    direction = +1 if kind == "LOW" else -1
    arah = "naik" if kind == "LOW" else "turun"
    w("Momen: %s | pivot %s %.2f (swing %+.2f%%) -> harga berbalik %s"
      % (fmt_ts(t[i]), kind, c[i], swing, arah))
    for name, ma in (("EMA 9", e9), ("EMA 21", e21), ("SMA 50", s50)):
        lag, ket = slope_turn_lag(ma, i, direction)
        w("   %-7s berbalik arah: %s (%s)"
          % (name, ("%d candle" % lag) if lag is not None else "-", ket))
def avg_lag(ma, top3):
    vals, miss = [], 0
    for _, i, kind, _ in top3:
        lag, _ = slope_turn_lag(ma, i, +1 if kind == "LOW" else -1)
        if lag is None: miss += 1
        else: vals.append(lag)
    return (sum(vals) / len(vals) if vals else None), len(vals), miss

l9, n9, m9 = avg_lag(e9, top3)
l21, n21, m21 = avg_lag(e21, top3)
l50, n50, m50 = avg_lag(s50, top3)
w("Rata-rata lag kemiringan MA setelah pivot (dari 3 momen):")
w("  EMA 9 : %.1f candle (terukur %d/3, gagal berbalik %d)" % (l9, n9, m9))
w("  EMA 21: %.1f candle (terukur %d/3, gagal berbalik %d)" % (l21, n21, m21))
w("  SMA 50: %s (terukur %d/3, gagal berbalik %d dalam 20 candle)"
  % (("%.1f candle" % l50) if l50 is not None else "-", n50, m50))
w("Bacaan: EMA 9 paling cepat (1, 3, 7 candle; rata-rata 3,7) — tapi tidak selalu")
w("instan: pada pembalikan bertahap 18 Nov ia butuh 7 candle. EMA 21 rata-rata 5,3")
w("candle dan 1 kali sudah berbalik pada candle pivot. SMA 50 paling lambat: 1 kali")
w("tidak berbalik sama sekali dalam 20 candle (pembalikan 15 Nov 01:00 hanya berumur")
w("pendek, 2 candle kemudian harga sudah berbalik lagi), 1 kali berbalik di pivot,")
w("1 kali butuh 20 candle. Selisih EMA 9 vs SMA 50: ~6 candle pada momen yang")
w("terukur — di H1 itu ~6 jam keterlambatan konfirmasi.")

# ---- 2 momen sideways ----
w("")
w("--- 2 momen harga sideways (window 12 candle tersempit, range/mean) ---")
wins = []
for i in range(50, n - 12):
    seg = c[i:i + 12]
    rng = 100 * (max(seg) - min(seg)) / (sum(seg) / len(seg))
    wins.append((rng, i))
wins.sort()
picked = []
for rng, i in wins:
    if all(abs(i - j) > 12 for _, j in picked):
        picked.append((rng, i))
    if len(picked) == 2: break
for rng, i in picked:
    a, b = i, i + 11
    w("Sideways: %s s/d %s | range 12 candle %.2f%% | close %.2f -> %.2f"
      % (fmt_ts(t[a]), fmt_ts(t[b]), rng, c[a], c[b]))
    for name, ma in (("EMA 9", e9), ("EMA 21", e21), ("SMA 50", s50)):
        cnt, _ = count_crossings(c, ma, a, b)
        w("   harga memotong %-7s: %d kali dalam 12 candle" % (name, cnt))
    x, _ = count_crossings(e9, e21, a, b)
    w("   persilangan EMA 9/21 di dalam window: %d kali" % x)
w("Bacaan: saat sideways, EMA 9/21 dipotong harga berkali-kali dalam 12 jam (window 1:")
w("EMA 21 dipotong 3x; window 2: EMA 9 dan EMA 21 masing-masing 3x + EMA 9/21 bersilang")
w("2x = sinyal tren palsu). SMA 50 di window 1 hanya dipotong 1x, TAPI di window 2")
w("justru dipotong 5x — karena harga berosilasi persis di sekitar SMA 50 yang datar.")
w("Jadi whipsaw bukan monopoli EMA: MA mana pun yang sedang 'dipeluk' harga akan")
w("dipangkas bolak-balik. Bedanya, EMA 9/21 memberi sinyal palsu lebih sering dan")
w("lebih cepat (termasuk persilangan satu sama lain), sedangkan SMA 50 yang datar")
w("menandakan tidak ada tren — sinyalnya adalah 'jangan entry', bukan arah.")

# ---- SMA 200 sebagai filter vs sinyal cepat EMA ----
w("")
w("--- SMA 200 sebagai filter tren besar vs sinyal cepat EMA 9/21 ---")
def xc(a, b):
    res = []
    for i in range(1, n):
        if a[i - 1] <= b[i - 1] and a[i] > b[i]: res.append((i, "GOLDEN"))
        if a[i - 1] >= b[i - 1] and a[i] < b[i]: res.append((i, "DEATH"))
    return res
allx = xc(e9, e21)
warm = [x for x in allx if x[0] >= 50]   # setelah SMA 50 terbentuk (lewat pemanasan)
gold_below = [x for x in warm if x[1] == "GOLDEN" and c[x[0]] < e200[x[0]]]
gold_above = [x for x in warm if x[1] == "GOLDEN" and c[x[0]] > e200[x[0]]]
death_below = [x for x in warm if x[1] == "DEATH" and c[x[0]] < e200[x[0]]]
w("Persilangan EMA 9/21 setelah candle ke-50 (lewat pemanasan): %d" % len(warm))
w("  GOLDEN saat harga DI BAWAH EMA 200 (melawan rezim): %d" % len(gold_below))
w("  GOLDEN saat harga DI ATAS  EMA 200 (searah rezim) : %d" % len(gold_above))
w("  DEATH  saat harga DI BAWAH EMA 200 (searah rezim)  : %d" % len(death_below))
for i, d in gold_below:
    r8 = 100 * (c[i + 8] - c[i]) / c[i] if i + 8 < n else float("nan")
    w("   GOLDEN melawan rezim %s close %.2f | 8 candle berikut %+.2f%% %s"
      % (fmt_ts(t[i]), c[i], r8, "-> GAGAL lanjut naik" if r8 <= 0 else "-> lanjut naik"))
w("Bacaan: SEMUA golden cross EMA 9/21 di periode ini terjadi saat harga di bawah")
w("EMA 200 (dan 2 dari 5 juga di bawah SMA 50). 8 candle sesudah golden cross:")
w("3 dari 5 harga justru turun (-0,55%, -0,91%, -2,68%), 2 sisanya naik tipis")
w("(+0,04%, +0,75%) — tidak ada satu pun yang lanjut naik berarti. Sinyal cepat")
w("EMA yang berlawanan dengan filter SMA 200 = jebakan.")
w("SMA 200 di akhir periode: harga %.2f vs SMA 200 %.2f (%.2f%% di bawah) ->"
  % (c[-1], s200[-1], 100 * (c[-1] - s200[-1]) / s200[-1]))
w("filter tren besar berkata JANGAN cari long agresif di H1 saat ini.")

# ---- 2 simulasi paper trading ----
w("")
w("--- 2 simulasi paper trading (risiko 0,5%% = Rp50.000 ~ USD %.3f per simulasi) ---" % RISIKO_USD)
# Rencana A: SHORT mengikuti tren — death cross terakhir searah rezim
deaths = [x for x in warm if x[1] == "DEATH" and c[x[0]] < e200[x[0]] and c[x[0]] < s50[x[0]]]
ai, _ = deaths[-1]
entry = c[ai]; sl = e21[ai]; risk = sl - entry; tp = entry - 2 * risk
size = RISIKO_USD / risk
hasil, keluar, ji, ket = simulate_trade(t, c, h, l, ai, "short", sl, tp)
pnl_usd = (entry - keluar) * size if hasil != "OPEN" else (entry - c[-1]) * size
w("RENCANA A — SHORT mengikuti tren (kesimpulan: EMA cepat + filter SMA 200 searah)")
w("  Sinyal: DEATH cross EMA 9/21 %s | close %.2f | harga < EMA 200 (%.2f) dan < SMA 50 (%.2f)"
  % (fmt_ts(t[ai]), entry, e200[ai], s50[ai]))
w("  Alasan entry: tren besar turun (SMA 200 di atas harga), EMA 9 memotong EMA 21 ke")
w("  bawah = momentum pendek searah rezim; entry di close candle cross.")
w("  SL di atas EMA 21: %.2f | risiko %.2f USDT | TP 1:2 di %.2f | ukuran %.4f ETH"
  % (sl, risk, tp, size))
w("  Hasil: %s di %s (%.2f) — %s" % (hasil, fmt_ts(t[ji]), keluar, ket))
w("  P/L: %+.2f USDT = Rp%s (risiko awal Rp50.000)" % (pnl_usd, f"{pnl_usd * KURS:+,.0f}"))
# Rencana B: LONG konfirmasi — golden cross + harga di atas SMA 50 (tapi di bawah EMA 200)
golds = [x for x in warm if x[1] == "GOLDEN" and c[x[0]] > s50[x[0]]]
bi, _ = golds[-1]
entry = c[bi]; sl = e21[bi]; risk = entry - sl; tp = entry + 2 * risk
size = RISIKO_USD / risk
hasil, keluar, ji, ket = simulate_trade(t, c, h, l, bi, "long", sl, tp)
pnl_usd = (keluar - entry) * size if hasil != "OPEN" else (c[-1] - entry) * size
w("RENCANA B — LONG konfirmasi SMA 50 (tapi MELAWAN SMA 200) — uji batas kesimpulan")
w("  Sinyal: GOLDEN cross EMA 9/21 %s | close %.2f | harga > SMA 50 (%.2f) TAPI"
  % (fmt_ts(t[bi]), entry, s50[bi]))
w("  masih < EMA 200 (%.2f) dan < SMA 200 -> long ini melawan tren besar." % e200[bi])
w("  Alasan entry: EMA cepat berbalik naik + harga sudah di atas SMA 50 (konfirmasi")
w("  menengah). Diuji justru untuk membuktikan: konfirmasi SMA 50 saja TIDAK cukup")
w("  bila SMA 200 masih di atas harga.")
w("  SL di bawah EMA 21: %.2f | risiko %.2f USDT | TP 1:2 di %.2f | ukuran %.4f ETH"
  % (sl, risk, tp, size))
w("  Hasil: %s di %s (%.2f) — %s" % (hasil, fmt_ts(t[ji]), keluar, ket))
w("  P/L: %+.2f USDT = Rp%s (risiko awal Rp50.000)" % (pnl_usd, f"{pnl_usd * KURS:+,.0f}"))

w("")
w("--- Kesimpulan ---")
w("1) EMA 9/21 berbalik arah lebih cepat dari SMA 50 saat harga berbalik tajam")
w("   (rata-rata EMA 9: 3,7 candle; EMA 21: 5,3; SMA 50: ~10 candle pada momen")
w("   yang terukur, 1 kali tidak berbalik sama sekali dalam 20 candle), karena EMA")
w("   memberi bobot lebih besar pada harga terbaru.")
w("2) Kecepatan itu berbalik menjadi kelemahan saat sideways: EMA 9/21 dipotong harga")
w("   berkali-kali dalam 12 jam dan bersilang palsu 1-2x per window; SMA 50 yang datar")
w("   menandakan tidak ada tren — sinyalnya adalah 'jangan entry' (dan bila harga")
w("   memeluk SMA 50, ia pun ikut terpotong bolak-balik).")
w("3) SMA 200 adalah filter tren besar: di periode ini harga -20% dan seluruh golden")
w("   cross EMA 9/21 terjadi di bawah EMA 200, lalu mayoritas gagal. EMA cocok untuk")
w("   entry cepat HANYA bila searah SMA 200; bila melawan, SMA lebih aman dipakai")
w("   sebagai konfirmasi untuk TIDAK entry (Rencana B membuktikannya: long di atas")
w("   SMA 50 tapi di bawah EMA 200 tetap merugi).")

w("")
w("--- Kuis resmi (reviewId 19) ---")
w("Soal: Di chart ETH/USDT 15 menit, harga sideways dan berulang kali naik-turun")
w("memotong EMA 20 dalam waktu singkat, sementara SMA 50 bergerak relatif datar.")
w("Apa keputusan paling tepat berdasarkan sifat EMA dan SMA?")
w("JAWABAN: [1]")
w("Penalaran: EMA 20 memberi bobot besar pada harga terbaru sehingga sangat responsif")
w("— persis sifat yang membuat EMA 9 di data H1 ini berbalik rata-rata 3,7 candle")
w("setelah pivot, ~6 candle lebih cepat dari SMA 50, tetapi juga yang membuatnya")
w("dipotong harga berkali-kali saat sideways (whipsaw; terbukti di 2 window")
w("sideways di atas). Mengikuti setiap perpotongan")
w("EMA 20 (opsi 0) berarti masuk-keluar berulang dan merugi oleh noise. SMA 50 yang")
w("datar menandakan tidak ada tren — jadi keputusan tepat adalah mengabaikan sebagian")
w("besar sinyal EMA 20, lalu menunggu konfirmasi tren dari SMA 50 atau pergerakan")
w("harga yang jelas. Opsi 2 salah: menyentuh SMA 200 saja bukan sinyal entry tanpa")
w("konfirmasi lain. Opsi 3 salah: kedua MA tetap berguna sebagai konteks/filter tren,")
w("bukan tidak berguna — yang tidak berguna adalah memakainya sebagai pemicu entry")
w("mentah saat sideways.")

report = "\n".join(L)
print(report)
open(OUT, "w").write(report + "\n")
print("\n[tersimpan: %s]" % OUT)
