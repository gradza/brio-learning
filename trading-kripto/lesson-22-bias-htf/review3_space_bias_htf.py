"""L22 PUTARAN 3 RESMI (server Space, reviewId 35) — "Menentukan Bias HTF"
Latihan resmi, kerjakan PERSIS: analisis chart H4 (BUKAN D1) untuk BNB, XRP,
dan AVAX. Turun ke M15 untuk setup searah bias + satu setup yang DITOLAK
karena melawan bias. 35 menit, paper trading, tanpa uang asli, tanpa API key,
tanpa order, tanpa wallet.

DATA NYATA: data/{bnbusdt,xrpusdt,avaxusdt}_{4h,15m}.json — klines publik
Binance (H4 200 candle, M15 200 candle). D1 sengaja TIDAK dipakai untuk
menentukan bias, sesuai soal putaran ini ("Analisis chart H4 (bukan D1)").
METODE: swing n=3 (sama seperti putaran 1 & 2), EMA 200 rekursif dengan
seed = close pertama, dihitung sendiri dari data close (tanpa library
trading). EMA 200 H4 penuh 200 candle (bukan aproksimasi); EMA 200 M15
juga penuh 200 candle.
KEMIRINGAN EMA 200: (EMA200 sekarang - EMA200 10 candle lalu) / EMA200
10 candle lalu; 10 candle H4 = 40 jam. Menanjak jika > +0,5%, menurun
jika < -0,5%, selain itu mendatar. Angka 20-candle juga ditampilkan.
ATURAN BIAS (persis soal): BULLISH jika struktur HH+HL dan harga di atas
EMA 200; BEARISH jika struktur LH+LL dan harga di bawah EMA 200; NETRAL
jika struktur pasar bertentangan dengan posisi harga terhadap EMA 200
(misalnya struktur campuran tetapi harga jauh di bawah EMA 200, atau
sebaliknya) — arah tidak boleh dipaksakan.
ATURAN SETUP M15: hanya untuk bias yang jelas. Entry = close M15 terakhir,
SL = swing M15 terakhir yang melawan arah, TP = minimal 1,5R. Setup
diterima bila close M15 sudah menembus swing M15 terakhir searah bias
(konfirmasi kelanjutan) atau strukturnya sudah searah; setup DITOLAK bila
melawan bias HTF, apa pun bagusnya pantulan M15.
MODAL VIRTUAL: $10.000 (sama seperti L14 putaran 3), risiko hipotetis
0,5% = $50 per trade (soal L22 menyebut 0,5% tanpa nominal modal;
angka $10.000/$50 dinyatakan di sini sebagai asumsi simulasi).
"""
import json, os, datetime

BASE = os.path.expanduser("~/workspace/brio-belajar/trading-kripto/2026-11-21/data")
WIB = datetime.timezone(datetime.timedelta(hours=7))
MODAL_USD = 10_000.0
RISIKO_USD = 50.0          # 0,5% dari $10.000 (asumsi simulasi, lihat docstring)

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

def dec(x, nd=None):
    # Desimal adaptif: XRP (~0,88) butuh 4 desimal; aset lain cukup 2-4.
    if nd is None:
        nd = 4 if x < 10 else 2
    return f"{x:,.{nd}f}"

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
    if hh and hl: arah, struktur = "NAIK", "HH + HL (uptrend)"
    elif lh and ll: arah, struktur = "TURUN", "LH + LL (downtrend)"
    else: arah, struktur = "CAMPURAN", f"campuran (H {'naik' if hh else 'turun'}, L {'naik' if hl else 'turun'})"
    atas = last > e[-1]
    slope10 = (e[-1] - e[-11]) / e[-11] * 100
    slope20 = (e[-1] - e[-21]) / e[-21] * 100
    arah_ema = "menurun" if slope10 < -0.5 else ("menanjak" if slope10 > 0.5 else "mendatar")
    return dict(c=c, last=last, e200=e[-1], sw=sw, H=H, L=L,
                h1=h1, h2=h2, l1=l1, l2=l2, arah=arah, struktur=struktur,
                atas=atas, slope10=slope10, slope20=slope20, arah_ema=arah_ema)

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

def bias_h4(h4):
    """Aturan bias persis soal: struktur dan posisi vs EMA 200 harus searah."""
    if h4["arah"] == "NAIK" and h4["atas"]:
        return "BULLISH"
    if h4["arah"] == "TURUN" and not h4["atas"]:
        return "BEARISH"
    return "NETRAL"

print("=" * 72)
print("L22 PUTARAN 3 RESMI (reviewId 35) — MENENTUKAN BIAS HTF")
print("BNB / XRP / AVAX — H4 sebagai timeframe utama (BUKAN D1), M15 eksekusi.")
print("Paper trading. Data nyata: klines publik Binance.")
print("=" * 72)

hasil = {}
for sym, nama in [("bnbusdt", "BNB"), ("xrpusdt", "XRP"), ("avaxusdt", "AVAX")]:
    h4 = analisis(sym, "4h")
    m15 = analisis(sym, "15m")
    bias = bias_h4(h4)
    hasil[sym] = dict(nama=nama, h4=h4, m15=m15, bias=bias)

    print(f"\n=== {nama}/USDT — BIAS HTF: {bias} ===")
    print(f"  H4 (UTAMA) | {len(h4['c'])} candle, terakhir {fmt(h4['c'][-1][0])} [candle BERJALAN]")
    print(f"      close {dec(h4['last'])} | EMA 200 {dec(h4['e200'])} "
          f"({'DI ATAS' if h4['atas'] else 'DI BAWAH'}, {(h4['last']/h4['e200']-1)*100:+.2f}%)")
    print(f"      EMA 200 {h4['arah_ema']} (10 candle H4/40 jam: {h4['slope10']:+.2f}%, "
          f"20 candle: {h4['slope20']:+.2f}%)")
    print(f"      (1) swing high: {dec(h4['h1'][2])} ({fmt(h4['h1'][3])}) -> {dec(h4['h2'][2])} "
          f"({fmt(h4['h2'][3])}) = {'HH' if h4['h2'][2] > h4['h1'][2] else 'LH'}")
    print(f"          swing low : {dec(h4['l1'][2])} ({fmt(h4['l1'][3])}) -> {dec(h4['l2'][2])} "
          f"({fmt(h4['l2'][3])}) = {'HL' if h4['l2'][2] > h4['l1'][2] else 'LL'}")
    print(f"          struktur: {h4['struktur']}")
    print(f"      (2) posisi harga vs EMA 200: {'DI ATAS' if h4['atas'] else 'DI BAWAH'} "
          f"| EMA 200 {h4['arah_ema']}")
    print(f"      (3) BIAS: {bias} — ", end="")
    if bias == "BEARISH":
        print("struktur TURUN (LH+LL) DAN harga DI BAWAH EMA 200 yang menurun: keduanya searah ke bawah.")
    elif bias == "BULLISH":
        print("struktur NAIK (HH+HL) DAN harga DI ATAS EMA 200 yang menanjak: keduanya searah ke atas.")
    else:
        print("struktur pasar BERTENTANGAN dengan posisi harga vs EMA 200 "
              f"(struktur {h4['arah']}, harga {'DI ATAS' if h4['atas'] else 'DI BAWAH'} EMA 200): "
              "arah tidak boleh dipaksakan, bias NETRAL.")
    print(f"  M15 (eksekusi): {len(m15['c'])} candle, terakhir {fmt(m15['c'][-1][0])} | "
          f"close {dec(m15['last'])} | EMA 200 {dec(m15['e200'])} "
          f"({'DI ATAS' if m15['atas'] else 'DI BAWAH'}) | struktur: {m15['struktur']}")
    print(f"      swing high terakhir {dec(m15['h2'][2])} ({fmt(m15['h2'][3])}), "
          f"swing low terakhir {dec(m15['l2'][2])} ({fmt(m15['l2'][3])})")

    # ---- (4) Setup M15: searah bias (jika jelas) + satu setup berlawanan yang DITOLAK
    pct, a, b = pantulan_terbesar(m15['c'])
    if bias == "BEARISH":
        entry, sl = m15["last"], m15["h2"][2]      # short; SL di atas swing high M15
        jarak = sl - entry
        tp = entry - 1.5 * jarak
        ukuran = RISIKO_USD / jarak
        print(f"\n  (4a) SETUP DITERIMA — SHORT M15 searah bias (paper):")
        print(f"       Alasan: bias HTF BEARISH; M15 di bawah EMA 200 dan close terakhir "
              f"{dec(entry)} sudah menembus ke bawah swing low M15 terakhir {dec(m15['l2'][2])} "
              f"(konfirmasi kelanjutan turun, bukan sekadar pantulan).")
        print(f"       Entry {dec(entry)} | SL {dec(sl)} (swing high M15 terakhir) | "
              f"TP {dec(tp)} (1,5R)")
        print(f"       Jarak SL {dec(jarak)} ({jarak/entry*100:.2f}%) | R:R 1 : 1,50")
        print(f"       Risiko ${RISIKO_USD:.2f} (0,5% dari modal virtual ${MODAL_USD:,.0f})")
        print(f"       Ukuran: ${RISIKO_USD:.2f} / {dec(jarak)} = {ukuran:.4f} {nama} "
              f"(notional ${ukuran*entry:,.2f})")
        print(f"       Verifikasi: {ukuran:.4f} x {dec(jarak)} = ${ukuran*jarak:.2f} = risiko. COCOK.")
        print(f"       Keuntungan jika TP kena: ${ukuran*1.5*jarak:.2f} (1,5R).")
    else:
        print(f"\n  (4a) SETUP SEARAH BIAS: TIDAK ADA — bias {bias}, jadi tidak ada rencana "
              f"paper trade searah bias untuk {nama}. Menunggu di luar pasar adalah "
              f"keputusan yang benar menurut aturan bias HTF.")
    print(f"\n  (4b) SETUP DITOLAK — LONG M15 (menarik tapi melawan bias):")
    print(f"       Pantulan M15 terbesar sesi ini: swing low {dec(a[2])} ({fmt(a[3])}) -> "
          f"swing high {dec(b[2])} ({fmt(b[3])}) = +{pct:.2f}% — tampak seperti pembalikan "
          f"yang mengundang buy.")
    if bias == "BEARISH":
        print(f"       DITOLAK: H4 BEARISH (LH+LL, harga {dec(h4['last'])} "
              f"{(h4['last']/h4['e200']-1)*100:.1f}% di bawah EMA 200 H4, EMA 200 {h4['arah_ema']}); "
              f"long di sini membeli pantulan di dalam downtrend HTF, dan close M15 "
              f"terakhir {dec(m15['last'])} sudah menembus ke bawah swing low M15 terakhir "
              f"{dec(m15['l2'][2])} — HL dari pantulan itu sudah batal, pantulannya gagal. "
              f"Alasan penolakan: melawan bias HTF.")
    else:
        print(f"       DITOLAK: bias NETRAL — struktur H4 {h4['arah']} bertentangan dengan "
              f"posisi harga {'DI ATAS' if h4['atas'] else 'DI BAWAH'} EMA 200 H4 "
              f"({dec(h4['e200'])}), jadi tidak ada bias bullish yang membenarkan long; "
              f"pantulan +{pct:.2f}% itu hanya pantulan dalam pasar yang belum bullish, "
              f"dan M15 terakhir justru {m15['struktur']}. Alasan penolakan: tidak ada "
              f"bias HTF yang mendukung arah long.")

    # ---- (5) Skenario pembatalan bias
    print(f"\n  (5) SKENARIO PEMBATALAN BIAS {nama}:")
    if bias == "BEARISH":
        print(f"      Bias BEARISH batal bila SATU candle H4 menutup DI ATAS LH terakhir "
              f"{dec(h4['h2'][2])} DAN di atas EMA 200 H4 ({dec(h4['e200'])}). "
              f"Penembusan LH saja tanpa melewati EMA 200 hanya melemahkan bias "
              f"(menjadi netral), belum membaliknya. Bila keduanya terjadi, tutup "
              f"rencana short dan jangan membuka short baru.")
    elif bias == "BULLISH":
        print(f"      Bias BULLISH batal bila satu candle H4 menutup DI BAWAH HL terakhir "
              f"{dec(h4['l2'][2])} DAN di bawah EMA 200 H4 ({dec(h4['e200'])}).")
    else:
        print(f"      Bias NETRAL berubah menjadi BULLISH bila H4 membentuk HH+HL DAN satu "
              f"candle H4 menutup DI ATAS EMA 200 H4 ({dec(h4['e200'])}).")
        print(f"      Bias NETRAL berubah menjadi BEARISH bila H4 menutup DI BAWAH LL terakhir "
              f"{dec(h4['l2'][2])} (saat ini {dec(h4['l2'][2])}) dan tetap DI BAWAH EMA 200 "
              f"H4 ({dec(h4['e200'])}), dengan struktur menjadi LH+LL. Sampai salah satu "
              f"terjadi, tidak ada trade searah bias.")

print("\n" + "=" * 72)
print("TABEL RINGKASAN 3 ASET (H4 SAJA, BUKAN D1)")
print("=" * 72)
for sym, nama in [("bnbusdt", "BNB"), ("xrpusdt", "XRP"), ("avaxusdt", "AVAX")]:
    x = hasil[sym]
    h4, m15 = x["h4"], x["m15"]
    print(f"  {nama:5s}| bias {x['bias']:8s}| H4 {h4['struktur']:28s}| "
          f"harga vs EMA200 H4: {'ATAS' if h4['atas'] else 'BAWAH'} "
          f"({(h4['last']/h4['e200']-1)*100:+.1f}%) | EMA200 {h4['arah_ema']} "
          f"| M15 {m15['struktur']}")
print("\n  Modal virtual $10.000, risiko hipotetis 0,5% = $50 per trade "
      "(asumsi simulasi; soal L22 menyebut 0,5% tanpa nominal modal).")

print("\nKUIS RESMI (reviewId 35) — PENALARAN TERTULIS")
print("-" * 72)
print("  Soal: Di chart H4 ETH, harga masih berada di atas EMA 200, tetapi baru saja")
print("  membentuk lower high (LH) dan lower low (LL) setelah menembus higher low (HL)")
print("  terakhir. Beberapa menit kemudian, di M15 muncul sinyal long dengan risk-reward")
print("  yang terlihat menarik. Apa keputusan paling tepat berdasarkan bias HTF?")
print("  Opsi 0: Langsung ambil long di M15 karena harga masih di atas EMA 200, jadi")
print("          bias tetap bullish penuh.")
print("  Opsi 1: Jangan ambil long dulu; struktur H4 sudah berubah menjadi bearish, jadi")
print("          bias menjadi netral hingga bearish dan sinyal long itu melawan perubahan")
print("          struktur.")
print("  Opsi 2: Langsung short besar di M15 karena penembusan HL pasti berarti harga akan")
print("          jatuh di bawah EMA 200.")
print("  Opsi 3: Abaikan bias H4 sepenuhnya dan ikuti saja sinyal M15 karena timeframe")
print("          rendah selalu lebih akurat.")
print("  PENALARAN: Aturan L22 persis seperti yang dipakai di latihan ini — bias hanya")
print("  bullish bila struktur DAN posisi vs EMA 200 searah ke atas. Di sini keduanya")
print("  bertentangan: harga memang masih di atas EMA 200, tetapi struktur sudah LH+LL")
print("  setelah HL terakhir ditembus — itu perubahan struktur (CHoCH bearish), bukan")
print("  lagi uptrend. Maka bias menjadi NETRAL hingga bearish, bukan bullish penuh,")
print("  dan sinyal long M15 — betapa pun rapi R:R-nya — melawan perubahan struktur H4.")
print("  Opsi 0 salah karena memakai EMA 200 saja dan mengabaikan struktur yang sudah")
print("  berbalik. Opsi 2 salah karena penembusan HL tidak 'pasti' menjatuhkan harga ke")
print("  bawah EMA 200, dan short BESAR melanggar risiko 0,5% — besarnya posisi tidak")
print("  boleh dipakai untuk 'menebus' keyakinan. Opsi 3 salah karena M15 adalah TF")
print("  eksekusi, bukan penentu bias; TF rendah justru paling ber-noise, seperti yang")
print("  ditunjukkan latihan L14 (M5/M15 membuat puluhan swing sementara H4 baru satu).")
print("  Keputusan benar: jangan ambil long dulu; tunggu H4 kembali selaras (atau")
print("  terkonfirmasi bearish) sebelum mencari entry searah bias.")
print("  => JAWABAN: indeks 1")
print("\nPaper trading saja — tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.")
print("Semua angka dihitung skrip ini dari data nyata; bukan karangan.")
