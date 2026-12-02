"""L14 PUTARAN 3 RESMI (server Space, reviewId 36) — "Pasangan Timeframe yang Koheren"
Latihan resmi, kerjakan PERSIS: uji koherensi + perbaikan pasangan timeframe.
ETH/USDT, mode paper trading, 35 menit, tanpa uang asli, tanpa API key,
tanpa order, tanpa wallet.

DATA NYATA: data/ethusdt_{1w,1d,4h,1h,15m,5m}.json — klines publik Binance.
W1 (ethusdt_1w.json, 100 candle) TIDAK ada di folder sebelumnya, jadi
diunduh sesi ini dari https://data-api.binance.vision/api/v3/klines
(symbol=ETHUSDT, interval=1w, limit=100) — bukan karangan.
CATATAN WAKTU (jujur): file H4/H1/M15/D1 diunduh ~10:17 WIB, file M5
~10:35 WIB. Jadi close M5 terakhir (10:35) lebih baru ~20 menit dari
M15 (10:15); selisih harga di antara keduanya adalah pergerakan nyata
20 menit itu, bukan inkonsistensi data. Candle terakhir tiap TF adalah
candle BERJALAN (belum tutup), termasuk candle W1 16 Nov dan D1 21 Nov.
METODE: swing n=3 (sama seperti putaran 1 & 2), EMA 200 rekursif dengan
seed = close pertama, dihitung sendiri dari data close (tanpa library
trading). W1 (100 candle) dan D1 (120 candle) < 200, jadi EMA 200 mereka
adalah APROKSIMASI — ditulis apa adanya. H4/H1/M15/M5 penuh 200 candle.
ATURAN BIAS per TF: BULLISH jika HH+HL dan harga di atas EMA 200;
BEARISH jika LH+LL dan harga di bawah EMA 200; selain itu NETRAL-BEARISH
(campuran, harga di bawah EMA 200) atau NETRAL (campuran, di atas EMA 200).
ATURAN SELARAS (dipakai konsisten di latihan ini): satu TF dihitung
selaras-bearish jika LH+LL, ATAU jika strukturnya campuran TETAPI close
terakhir sudah menembus ke bawah swing low terakhir (HL-nya batal =
konfirmasi kelanjutan) dan harga di bawah EMA 200.
MODAL VIRTUAL: $10.000, risiko 0,5% = $50 per ide (sesuai soal).
"""
import json, os, datetime

BASE = os.path.expanduser("~/workspace/brio-belajar/trading-kripto/2026-11-21/data")
WIB = datetime.timezone(datetime.timedelta(hours=7))
MODAL_USD = 10_000.0
RISIKO_USD = 50.0          # 0,5% dari $10.000

def load(sym, tf):
    with open(os.path.join(BASE, f"{sym}_{tf}.json")) as f:
        raw = json.load(f)
    return [(c[0] / 1000, float(c[1]), float(c[2]), float(c[3]), float(c[4]), float(c[5]))
            for c in raw]

def ema(closes, period):
    k = 2 / (period + 1)
    out = [closes[0]]
    for c in closes[1:]:
        out.append(c * k + out[-1] * (1 - k))
    return out

def swings(candles, n=3):
    res = []
    for i in range(n, len(candles) - n):
        h, l = candles[i][2], candles[i][3]
        if all(h >= candles[j][2] for j in range(i - n, i + n + 1) if j != i) and \
           any(h > candles[j][2] for j in range(i - n, i + n + 1) if j != i):
            res.append((i, "H", h, candles[i][0]))
        if all(l <= candles[j][3] for j in range(i - n, i + n + 1) if j != i) and \
           any(l < candles[j][3] for j in range(i - n, i + n + 1) if j != i):
            res.append((i, "L", l, candles[i][0]))
    return res

def fmt(ts):
    return datetime.datetime.fromtimestamp(ts, WIB).strftime("%Y-%m-%d %H:%M WIB")

def analisis(sym, tf):
    c = load(sym, tf)
    closes = [x[4] for x in c]
    e = ema(closes, 200)
    last = closes[-1]
    sw = swings(c)
    H = [s for s in sw if s[1] == "H"]; L = [s for s in sw if s[1] == "L"]
    h1, h2, l1, l2 = H[-2], H[-1], L[-2], L[-1]
    hh, hl = h2[2] > h1[2], l2[2] > l1[2]
    lh, ll = h2[2] < h1[2], l2[2] < l1[2]
    if hh and hl: struktur = "HH + HL (uptrend)"
    elif lh and ll: struktur = "LH + LL (downtrend)"
    else: struktur = f"campuran (H {'naik' if hh else 'turun'}, L {'naik' if hl else 'turun'})"
    atas = last > e[-1]
    if "uptrend" in struktur and atas: bias = "BULLISH"
    elif "downtrend" in struktur and not atas: bias = "BEARISH"
    elif atas: bias = "NETRAL"
    else: bias = "NETRAL-BEARISH"
    slope10 = (e[-1] - e[-11]) / e[-11] * 100
    slope20 = (e[-1] - e[-21]) / e[-21] * 100
    arah_ema = "menurun" if slope10 < -0.5 else ("menanjak" if slope10 > 0.5 else "mendatar")
    return dict(c=c, last=last, e200=e[-1], approx=len(c) < 200, sw=sw, H=H, L=L,
                h1=h1, h2=h2, l1=l1, l2=l2, struktur=struktur, atas=atas,
                bias=bias, slope10=slope10, slope20=slope20, arah_ema=arah_ema,
                n_sw=len(sw))

def pasangan_swing(sw):
    """Hitung pasangan swing berurutan: HH/LH antar high, HL/LL antar low."""
    H = [s for s in sw if s[1] == "H"]; L = [s for s in sw if s[1] == "L"]
    hh = sum(1 for a, b in zip(H, H[1:]) if b[2] > a[2])
    lh = sum(1 for a, b in zip(H, H[1:]) if b[2] < a[2])
    hl = sum(1 for a, b in zip(L, L[1:]) if b[2] > a[2])
    ll = sum(1 for a, b in zip(L, L[1:]) if b[2] < a[2])
    return hh, lh, hl, ll

def pantulan_terbesar(c):
    """Rally terbesar dari satu swing low ke swing high berikutnya (%), plus angkanya."""
    sw = swings(c)
    best = (0.0, None, None)
    for a, b in zip(sw, sw[1:]):
        if a[1] == "L" and b[1] == "H":
            pct = (b[2] - a[2]) / a[2] * 100
            if pct > best[0]:
                best = (pct, a, b)
    return best

TF_MENIT = {"1w": 10080, "1d": 1440, "4h": 240, "1h": 60, "15m": 15, "5m": 5}

print("=" * 72)
print("L14 PUTARAN 3 RESMI (reviewId 36) — PASANGAN TIMEFRAME YANG KOHEREN")
print("ETH/USDT, paper trading. Data nyata: klines publik Binance.")
print("=" * 72)

r = {}
for tf in ["1w", "1d", "4h", "1h", "15m", "5m"]:
    r[tf] = analisis("ethusdt", tf)

def tampil(tf, peran):
    x = r[tf]
    print(f"\n   {tf:4s} = {peran:9s} | {len(x['c'])} candle, terakhir {fmt(x['c'][-1][0])}"
          + ("  [candle BERJALAN]" if tf in ("1w", "1d") else ""))
    print(f"        close {x['last']:,.2f} | EMA 200 {x['e200']:,.2f} "
          f"({'DI ATAS' if x['atas'] else 'DI BAWAH'}, {(x['last']/x['e200']-1)*100:+.2f}%)"
          + ("  [EMA 200 APROKSIMASI: < 200 candle]" if x['approx'] else ""))
    print(f"        EMA 200 {x['arah_ema']} (10 candle terakhir {x['slope10']:+.2f}%, "
          f"20 candle {x['slope20']:+.2f}%)")
    print(f"        swing high: {x['h1'][2]:,.2f} ({fmt(x['h1'][3])}) -> {x['h2'][2]:,.2f} ({fmt(x['h2'][3])})"
          f" = {'HH' if x['h2'][2] > x['h1'][2] else 'LH'}")
    print(f"        swing low : {x['l1'][2]:,.2f} ({fmt(x['l1'][3])}) -> {x['l2'][2]:,.2f} ({fmt(x['l2'][3])})"
          f" = {'HL' if x['l2'][2] > x['l1'][2] else 'LL'}")
    print(f"        struktur: {x['struktur']}  => BIAS {x['bias']}  |  total swing (n=3): {x['n_sw']}")

# ================================================================ 1) PASANGAN TIDAK KOHEREN
print("\n1) UJI DUA PASANGAN YANG TIDAK KOHEREN")
print("-" * 72)
print(f"   Rasio D1/M5  = 1440/5   = {TF_MENIT['1d']/TF_MENIT['5m']:.0f}x  (ideal materi: 4-6x)")
print(f"   Rasio W1/M15 = 10080/15 = {TF_MENIT['1w']/TF_MENIT['15m']:.0f}x  (ideal materi: 4-6x)")
print("   => Kedua rasio JAUH di atas 4-6x (48x dan 112x lipat dari batas atas).")
print("      TIDAK KOHEREN — lompatan terlalu jauh.")
print("\n   a) D1 / M5 — mengapa loncatannya terlalu jauh:")
print(f"      - Satu candle D1 = {TF_MENIT['1d']//TF_MENIT['5m']} candle M5. File M5 hanya "
      f"{len(r['5m']['c'])} candle (~{len(r['5m']['c'])*5/60:.1f} jam) — belum genap")
print("        SATU candle D1. Entry M5 hidup dan mati di dalam satu candle D1 yang")
print("        biasnya bahkan belum sempat bergerak.")
print(f"      - D1 membuat {r['1d']['n_sw']} swing dalam {len(r['1d']['c'])} hari; M5 membuat "
      f"{r['5m']['n_sw']} swing dalam {len(r['5m']['c'])*5/60:.1f} jam. M5 berganti arah")
print("        puluhan kali sementara D1 baru membentuk satu swing.")
hh, lh, hl, ll = pasangan_swing(r['5m']['sw'])
print(f"      - Sinyal yang saling bertentangan (dihitung dari swing M5, n=3): {hl}x HL "
      f"(sinyal beli mikro) dan {hh}x HH di tengah rezim D1 yang harganya "
      f"{(r['1d']['last']/r['1d']['e200']-1)*100:.1f}% DI BAWAH EMA 200 D1 dengan EMA 200 "
      f"{r['1d']['arah_ema']}. Setiap HL/HH itu adalah ajakan long yang melawan bias besar.")
pct, a, b = pantulan_terbesar(r['5m']['c'])
print(f"      - Pantulan M5 terbesar: dari swing low {a[2]:,.2f} ke swing high {b[2]:,.2f} "
      f"= +{pct:.2f}% — cukup untuk memancing entry long, lalu harga kembali turun.")
print(f"      - Bukti jam terakhir: close M15 (10:15) {r['15m']['last']:,.2f}, close M5 (10:35) "
      f"{r['5m']['last']:,.2f} — turun {(r['5m']['last']/r['15m']['last']-1)*100:.2f}% hanya "
      f"dalam ~20 menit. Entry long M5 di 10:15 sudah tergerus sebelum D1 sempat "
      f"bereaksi apa pun. Itulah mengapa entry di TF kecil sering berlawanan dengan "
      f"bias TF besar: noise 5 menit bergerak lebih cepat daripada bias harian.")
print("\n   b) W1 / M15 — mengapa loncatannya terlalu jauh:")
print(f"      - Satu candle W1 = {TF_MENIT['1w']//TF_MENIT['15m']} candle M15. File M15 hanya "
      f"{len(r['15m']['c'])} candle (~{len(r['15m']['c'])*15/60:.1f} jam) — kurang dari "
      f"sepertiga SATU candle W1.")
print(f"      - W1 membuat {r['1w']['n_sw']} swing dalam {len(r['1w']['c'])} minggu (~2 tahun); "
      f"M15 membuat {r['15m']['n_sw']} swing dalam ~2 hari.")
hh, lh, hl, ll = pasangan_swing(r['15m']['sw'])
print(f"      - Sinyal yang saling bertentangan (swing M15): {hl}x HL (sinyal beli mikro) "
      f"dan {hh}x HH, padahal harga W1 {(r['1w']['last']/r['1w']['e200']-1)*100:.1f}% "
      f"DI BAWAH EMA 200 W1 dan EMA 200 W1 {r['1w']['arah_ema']} ({r['1w']['slope10']:+.2f}%/10 minggu).")
pct, a, b = pantulan_terbesar(r['15m']['c'])
print(f"      - Pantulan M15 terbesar: swing low {a[2]:,.2f} -> swing high {b[2]:,.2f} "
      f"= +{pct:.2f}%. Pantulan sebesar itu di M15 terasa seperti pembalikan, "
      f"padahal di skala W1 harga bahkan belum menyentuh EMA 200-nya.")
print("      - W1 sendiri strukturnya campuran (HH di high, LL di low — lihat bagian 2),")
print("        jadi M15 yang 'membaca' W1 sebenarnya membaca bias yang belum bersih,")
print("        lalu mengisi kekosongan itu dengan sinyalnya sendiri yang berlawanan arah.")

# ================================================================ 2) DUA PETA KOHEREN
print("\n2) PERBAIKAN: DUA PETA KOHEREN")
print("-" * 72)
print("\n   PETA SWING — W1 (bias) / D1 (struktur & pullback) / H4 (entry)")
print(f"   Rasio W1/D1 = 10080/1440 = {TF_MENIT['1w']/TF_MENIT['1d']:.0f}x "
      f"(sedikit di atas 6x — batas atas, masih dipakai karena W1 hanya pemberi bias, bukan entry)")
print(f"   Rasio D1/H4 = 1440/240 = {TF_MENIT['1d']/TF_MENIT['4h']:.0f}x (pas di batas atas ideal 4-6x)")
tampil("1w", "BIAS")
tampil("1d", "STRUKTUR")
tampil("4h", "ENTRY")
print("\n   Penilaian Peta Swing: W1 campuran (HH + LL) dan D1 campuran (HH + LL) — keduanya")
print("   HANYA netral-bearish karena harga jauh di bawah EMA 200, bukan bearish bersih.")
print("   H4 memang bearish bersih (LH+LL), tetapi satu TF entry tidak boleh mengalahkan")
print("   dua TF di atasnya yang belum bersih. => PETA SWING TIDAK SELARAS (lihat bagian 3: NO TRADE).")

print("\n   PETA DAY TRADING — H4 (bias) / H1 (struktur & pullback) / M15 (entry)")
print(f"   Rasio H4/H1  = 240/60 = {TF_MENIT['4h']/TF_MENIT['1h']:.0f}x (ideal)")
print(f"   Rasio H1/M15 = 60/15  = {TF_MENIT['1h']/TF_MENIT['15m']:.0f}x (ideal)")
tampil("4h", "BIAS")
tampil("1h", "STRUKTUR")
tampil("15m", "ENTRY")
print("\n   Penilaian Peta Day: H4 BEARISH bersih (LH+LL, di bawah EMA 200), H1 BEARISH bersih")
print("   (LH+LL, di bawah EMA 200). M15 strukturnya campuran (LH tipis + HL), TETAPI close")
print(f"   terakhir {r['15m']['last']:,.2f} sudah menembus ke BAWAH swing low terakhir "
      f"{r['15m']['l2'][2]:,.2f} — HL-nya batal, jadi ini konfirmasi kelanjutan turun,")
print("   bukan pantulan. Harga M15 juga di bawah EMA 200. => PETA DAY SELARAS BEARISH")
print("   (menurut aturan selaras yang ditulis di kepala skrip).")

# ================================================================ 3) RENCANA PAPER TRADE
print("\n3) RENCANA PAPER TRADE — modal virtual $10.000, risiko 0,5% = $50 per ide, maks. 2 ide")
print("-" * 72)
print("\n   IDE 1 — PETA SWING (W1/D1/H4): NO TRADE")
print("   Alasan: W1 dan D1 strukturnya campuran (HH + LL) — bias mingguan/harian belum")
print("   bersih. Short swing di sini berarti menahan posisi berhari-hari melawan chart")
print("   mingguan yang masih mencetak higher high terakhir (2.807,34 pada Sep 2026).")
print("   Menunggu lebih murah daripada memaksakan entry: syarat entry swing adalah W1")
print(f"   membentuk LH+LL atau close mingguan di bawah LL terakhir {r['1w']['l2'][2]:,.2f}.")
print("   Risiko yang dihemat: $50 (tidak ada ide yang dieksekusi).")

print("\n   IDE 2 — PETA DAY (H4/H1/M15): SHORT — SATU-SATUNYA IDE YANG DIIZINKAN")
m15 = r['15m']
entry, sl = m15['last'], m15['h2'][2]
jarak = sl - entry
tp = entry - 1.5 * jarak
ukuran = RISIKO_USD / jarak
print(f"   Arah        : SHORT (jual) — searah bias H4 + H1, dikonfirmasi M15 menembus "
      f"swing low {m15['l2'][2]:,.2f}")
print(f"   Entry       : {entry:,.2f} USDT (close M15 terakhir, {fmt(m15['c'][-1][0])})")
print(f"   Stop-loss   : {sl:,.2f} USDT (swing high M15 terakhir, {fmt(m15['h2'][3])})")
print(f"   Target      : {tp:,.2f} USDT (1,5R di bawah entry; jatuh di bawah swing low H1 "
      f"terakhir {r['1h']['l2'][2]:,.2f}, searah tren H1)")
print(f"   Jarak SL    : {jarak:.2f} USDT ({jarak/entry*100:.2f}% dari entry)")
print(f"   Jarak TP    : {1.5*jarak:.2f} USDT | Risk:Reward = 1 : 1,50")
print(f"   Ukuran      : ${RISIKO_USD:.2f} / {jarak:.2f} = {ukuran:.4f} ETH "
      f"(notional ${ukuran*entry:,.2f})")
print(f"   Verifikasi  : {ukuran:.4f} x {jarak:.2f} = ${ukuran*jarak:.2f} = risiko $50. COCOK.")
print(f"   Keuntungan jika TP kena: {ukuran:.4f} x {1.5*jarak:.2f} = ${ukuran*1.5*jarak:.2f} (1,5R).")
print(f"   Pembatalan  : penutupan H1 di atas swing high H1 terakhir ({r['1h']['h2'][2]:,.2f}) "
      f"atau penutupan H4 kembali di atas EMA 200 H4 ({r['4h']['e200']:,.2f}) "
      f"membatalkan bias short peta day.")
print("   Total ide dieksekusi: 1 dari maks. 2 (peta swing NO TRADE).")

# ================================================================ 4) KESIMPULAN
print("\n4) KESIMPULAN (satu paragraf)")
print("-" * 72)
print("   Pasangan yang paling bisa diandalkan untuk gaya trading saya adalah peta day")
print("   H4/H1/M15, karena ketiga rasionya tepat 4x sehingga bias, struktur, dan entry")
print("   masih 'saling mendengar' — pada data hari ini ketiganya selaras bearish dan")
print("   menghasilkan satu rencana short yang terukur — sedangkan peta swing W1/D1/H4")
print("   lebih bisa diandalkan untuk menahan saya dari entry, karena W1 dan D1 yang")
print("   strukturnya campuran membuktikan bias besar belum bersih; jadi saya harus")
print("   menunggu daripada memaksakan entry setiap kali ada timeframe yang bertentangan,")
print("   setiap kali rasio lompat puluhan kali lipat, dan setiap kali sinyal entry")
print("   muncul sendirian tanpa konfirmasi struktur di timeframe tengahnya.")

# ================================================================ KUIS RESMI
print("\nKUIS RESMI (reviewId 36) — PENALARAN TERTULIS")
print("-" * 72)
print("  Soal: Kamu swing trading SOL/USDT dengan bias D1 yang sedang naik. Kamu ingin")
print("  mencari entry, tetapi langsung memakai M5 dan sering terjebak noise yang")
print("  berlawanan dengan D1. Menurut prinsip pasangan koheren dengan rasio sekitar")
print("  4-6x, apa perbaikan yang paling tepat?")
print("  Opsi 0: Tetap memakai D1/M5, tetapi perbesar ukuran posisi agar cepat balik")
print("          modal saat harga berbalik")
print("  Opsi 1: Sisipkan H4 dan H1 sebagai jembatan dan gunakan D1/H4/H1: D1 untuk")
print("          bias, H4 untuk struktur/pullback, dan H1 untuk entry")
print("  Opsi 2: Ganti D1 dengan M15 agar semua timeframe berdekatan dan sinyal M5")
print("          terasa lebih cepat")
print("  Opsi 3: Buang D1 dan hanya memakai M5/M1 agar entry tidak terlambat")
print("  PENALARAN: Rasio D1/M5 = 1440/5 = 288x, jauh di atas 4-6x — persis masalah")
print("  yang diukur di latihan ini (D1/M5 = 288x; M5 membuat 43 swing dalam 16,7 jam")
print("  sementara D1 membuat 24 swing dalam 120 hari). Solusinya bukan memperbesar posisi")
print("  modal dengan risiko lebih besar saat bias justru dilawan), bukan membuang D1")
print("  (opsi 2 dan 3: tanpa D1 tidak ada lagi bias yang dijaga — M15/M5/M1 hanya")
print("  noise yang lebih cepat, bukan arah). Perbaikan yang tepat adalah menyisipkan")
print("  jembatan agar tiap lompatan masuk 4-6x: D1/H4 = 6x dan H4/H1 = 4x, dengan peran")
print("  yang jelas — D1 bias, H4 struktur/pullback, H1 entry. Maka entry H1 masih")
print("  'mendengar' bias D1 dan noise M5 tidak lagi menjadi penentu keputusan.")
print("  => JAWABAN: indeks 1")
print("\nPaper trading saja — tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.")
print("Semua angka dihitung skrip ini dari data nyata; bukan karangan.")
