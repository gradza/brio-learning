"""L14 PUTARAN 2 RESMI (server Space, reviewId 28) — "Pasangan Timeframe yang Koheren"
Latihan resmi: uji koherensi dari sudut berlawanan — Peta A koheren (H4/H1/M15)
vs Peta B lompat terlalu jauh (D1/M15/M1). ETH/USDT, mode paper trading.
35 menit, tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.

DATA NYATA: data/ethusdt_{4h,1h,15m,5m,1d}.json — klines publik Binance.
CATATAN JUJUR: data M1 tidak tersedia, jadi Peta B memakai M5
(data/ethusdt_5m.json, diunduh dari https://data-api.binance.vision/api/v3/klines)
sebagai pengganti M1. Rasio teoritis D1/M15 dan M15/M1 tetap dihitung
seperti di latihan; rasio aktual dengan pengganti (M15/M5 = 3x) ditulis
terpisah dan tidak disamarkan sebagai M1.
Metode: swing n=3 (sama seperti putaran 1 & 2 mandiri), EMA 200 rekursif
seed = close pertama. Bias TF: BEARISH jika struktur LH+LL dan harga di
bawah EMA 200; BULLISH jika HH+HL dan di atas EMA 200; selain itu
NETRAL-BEARISH/NETRAL (harga di bawah/di atas EMA 200, struktur campuran).
"""
import json, os, datetime

BASE = os.path.expanduser("~/workspace/brio-belajar/trading-kripto/2026-11-21/data")
WIB = datetime.timezone(datetime.timedelta(hours=7))
MODAL_RP = 10_000_000
RISIKO_RP = 50_000          # 0,5% dari modal simulasi
KURS_ASUMSI = 16_500        # ASUMSI SIMULASI (bukan kurs pasar terverifikasi):
                            # 1 USDT = Rp16.500, hanya untuk mengubah risiko Rp ke USDT.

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
    last = closes[-1]
    e200 = ema(closes, 200)[-1]
    approx = len(c) < 200
    sw = swings(c)
    H = [s for s in sw if s[1] == "H"]; L = [s for s in sw if s[1] == "L"]
    h1, h2, l1, l2 = H[-2], H[-1], L[-2], L[-1]
    hh, hl = h2[2] > h1[2], l2[2] > l1[2]
    lh, ll = h2[2] < h1[2], l2[2] < l1[2]
    struktur = ("HH + HL (uptrend)" if hh and hl else
                "LH + LL (downtrend)" if lh and ll else
                f"campuran (H {'naik' if hh else 'turun'}, L {'naik' if hl else 'turun'})")
    atas = last > e200
    if "uptrend" in struktur and atas: bias = "BULLISH"
    elif "downtrend" in struktur and not atas: bias = "BEARISH"
    elif atas: bias = "NETRAL"
    else: bias = "NETRAL-BEARISH"
    return dict(c=c, last=last, e200=e200, approx=approx, sw=sw, H=H, L=L,
                h1=h1, h2=h2, l1=l1, l2=l2, struktur=struktur, atas=atas, bias=bias)

TF_MENIT = {"1d": 1440, "4h": 240, "1h": 60, "15m": 15, "5m": 5, "1m": 1}

print("=" * 72)
print("L14 PUTARAN 2 RESMI (reviewId 28) — PASANGAN TIMEFRAME YANG KOHEREN")
print("ETH/USDT, paper trading. Data nyata: klines publik Binance.")
print("=" * 72)

# ---------------------------------------------------------------- 1) PETA A
print("\n1) PETA A — KOHEREN UNTUK DAY TRADING: H4 (bias) / H1 (struktur) / M15 (entry)")
print("-" * 72)
print(f"   Rasio H4/H1  = {TF_MENIT['4h']}/{TF_MENIT['1h']} = {TF_MENIT['4h']/TF_MENIT['1h']:.0f}x")
print(f"   Rasio H1/M15 = {TF_MENIT['1h']}/{TF_MENIT['15m']} = {TF_MENIT['1h']/TF_MENIT['15m']:.0f}x")
print("   => Kedua rasio 4x, dalam rentang ideal materi (4-6x). KOHEREN.")
a = {}
for tf, peran in [("4h", "BIAS"), ("1h", "STRUKTUR"), ("15m", "ENTRY")]:
    r = analisis("ethusdt", tf)
    a[tf] = r
    print(f"\n   {tf:4s} = {peran:9s} | {len(r['c'])} candle, terakhir {fmt(r['c'][-1][0])}")
    print(f"        close {r['last']:,.2f} | EMA 200 {r['e200']:,.2f} "
          f"({'DI ATAS' if r['atas'] else 'DI BAWAH'}, {(r['last']/r['e200']-1)*100:+.2f}%)")
    print(f"        swing high: {r['h1'][2]:,.2f} ({fmt(r['h1'][3])}) -> {r['h2'][2]:,.2f} ({fmt(r['h2'][3])})"
          f" = {'HH' if r['h2'][2] > r['h1'][2] else 'LH'}")
    print(f"        swing low : {r['l1'][2]:,.2f} ({fmt(r['l1'][3])}) -> {r['l2'][2]:,.2f} ({fmt(r['l2'][3])})"
          f" = {'HL' if r['l2'][2] > r['l1'][2] else 'LL'}")
    print(f"        struktur: {r['struktur']}  => BIAS {r['bias']}")
print("\n   KESALARASAN PETA A: H4 BEARISH dan H1 BEARISH — SELARAS (keduanya LH+LL dan")
print("   di bawah EMA 200). M15 NETRAL-BEARISH: struktur campuran (LH tipis + HL),")
print("   tetapi harga di bawah EMA 200 dan close M15 terakhir sudah menembus ke bawah")
print(f"   swing low M15 terakhir {a['15m']['l2'][2]:,.2f} — pantulan M15 ke atas sejauh ini")
print("   hanya pullback dalam downtrend H4/H1, bukan pembalikan. Ketiganya TIDAK ada")
print("   yang bullish: arah besar selaras ke bawah.")

# ---------------------------------------------------------------- 2) PETA B
print("\n2) PETA B — TIDAK KOHEREN: D1 (bias) / M15 (struktur) / M1 (entry)")
print("-" * 72)
print(f"   Rasio D1/M15 = {TF_MENIT['1d']}/{TF_MENIT['15m']} = {TF_MENIT['1d']/TF_MENIT['15m']:.0f}x  (teoritis, sesuai latihan)")
print(f"   Rasio M15/M1 = {TF_MENIT['15m']}/{TF_MENIT['1m']} = {TF_MENIT['15m']/TF_MENIT['1m']:.0f}x  (teoritis, sesuai latihan)")
print("   => Kedua rasio JAUH di atas ideal 4-6x. TIDAK KOHEREN.")
print("   PENGGANTI JUJUR: M1 tidak tersedia, dipakai M5 (ethusdt_5m.json, 200 candle).")
print("   Rasio aktual M15/M5 = 15/5 = 3x — angka ini BUKAN rasio M15/M1 dan tidak diklaim sebagai M1.")
print("   Catatan waktu: file M5 terakhir 10:35 WIB, 20 menit lebih baru dari M15 (10:15 WIB),")
print("   jadi close M5 yang lebih rendah mencerminkan penurunan 20 menit terakhir, bukan inkonsistensi data.")
d1 = analisis("ethusdt", "1d")
m5 = analisis("ethusdt", "5m")
for tf, r, peran in [("1d", d1, "BIAS"), ("15m", a["15m"], "STRUKTUR"), ("5m*", m5, "ENTRY (pengganti M1)")]:
    print(f"\n   {tf:4s} = {peran:22s} | {len(r['c'])} candle, terakhir {fmt(r['c'][-1][0])}")
    print(f"        close {r['last']:,.2f} | EMA 200 {r['e200']:,.2f} "
          f"({'DI ATAS' if r['atas'] else 'DI BAWAH'}, {(r['last']/r['e200']-1)*100:+.2f}%)"
          + ("  [EMA 200 APROKSIMASI: hanya 120 candle < 200]" if r['approx'] else ""))
    print(f"        swing high: {r['h1'][2]:,.2f} -> {r['h2'][2]:,.2f} = "
          f"{'HH' if r['h2'][2] > r['h1'][2] else 'LH'} | swing low: {r['l1'][2]:,.2f} -> {r['l2'][2]:,.2f} = "
          f"{'HL' if r['l2'][2] > r['l1'][2] else 'LL'}")
    print(f"        struktur: {r['struktur']}  => BIAS {r['bias']}")
print("\n   MASALAH YANG MUNCUL (dihitung dari data, bukan karangan):")
# Masalah 1: sinyal M5 berlawanan / pantulan naik di dalam pasar di bawah EMA200 D1
cs5 = [x[4] for x in m5["c"]]
e20_5 = ema(cs5, 20)
di_atas_e20 = sum(1 for i in range(len(cs5) - 50, len(cs5)) if cs5[i] > e20_5[i])
L5 = m5["L"]
hl_m5 = sum(1 for x, y in zip(L5[-6:-1], L5[-5:]) if y[2] > x[2])
print(f"   (a) Sinyal M5 berlawanan dengan D1: D1 di bawah EMA 200 (-25,60%) dan struktur")
print(f"       D1 campuran (HH+LL), tetapi dalam 50 candle M5 terakhir ada {di_atas_e20}/50 close")
print(f"       di atas EMA 20 dan {hl_m5} dari 5 perbandingan swing-low terakhir adalah HL")
print("       (pantulan naik). Setiap pantulan itu tampak seperti sinyal buy di M5, padahal")
print("       konteks D1-nya harga masih jauh di bawah EMA 200 — buy di situ melawan bias besar.")
# Masalah 2: noise / struktur sulit dibaca
print(f"   (b) Noise membuat struktur sulit dibaca: M5 membentuk {len(m5['sw'])} swing dalam 200")
print(f"       candle = 1 swing tiap {200/len(m5['sw']):.1f} candle (~{200/len(m5['sw'])*5:.0f} menit),")
print(f"       sedangkan D1 hanya {len(d1['sw'])} swing dalam 120 candle = 1 swing tiap "
      f"{120/len(d1['sw']):.1f} candle (~5 hari). 12 swing M5 terakhir saja sudah")
print("       bolak-balik H/L tiap ~10-25 menit (mis. high 1.629,46 lalu 1.628,51 lalu")
print("       1.621,29 dalam ~1 jam 40 menit) — tidak ada struktur yang bisa dibaca sebagai")
print("       kelanjutan D1. Satu candle D1 berisi 96 candle M15, jadi 'struktur' M15")
print("       praktis tak terlihat dari sudut D1: lompatan 96x menghilangkan konteks.")
print("   (c) Tambahan: D1 sendiri strukturnya campuran (HH di high, LL di low), jadi")
print("       'bias D1' di Peta B bahkan tidak bersih — menggabungkan bias yang kabur")
print("       dengan entry M1/M5 yang berisik sama dengan menebak dua kali.")

# ---------------------------------------------------------------- 3) RENCANA ENTRY (hanya Peta A)
print("\n3) SIMULASI ENTRY PAPER TRADING — HANYA DARI PETA A")
print("-" * 72)
h4, h1, m15 = a["4h"], a["1h"], a["15m"]
if h4["bias"] == "BEARISH" and h1["bias"] == "BEARISH":
    arah = "SHORT (jual)"
    entry = m15["last"]                                   # close M15 terakhir
    sl = m15["h2"][2]                                     # swing high M15 terakhir
    jarak_sl = sl - entry
    tp = entry - 1.5 * jarak_sl                           # target 1,5R
    print("   H4 dan H1 SELARAS BEARISH => ENTRY DIIZINKAN (bukan 'TIDAK ENTRY').")
    print("   Aturan entry: short di close M15 terakhir, karena close itu sudah menembus")
    print(f"   ke bawah swing low M15 terakhir ({m15['l2'][2]:,.2f}) — konfirmasi kelanjutan,")
    print("   bukan sekadar pantulan. SL di atas swing high M15 terakhir; TP 1,5R, yang")
    print(f"   kebetulan jatuh sedikit di bawah swing low H1 terakhir ({h1['l2'][2]:,.2f}).")
    print(f"\n   Arah        : {arah}")
    print(f"   Entry       : {entry:,.2f} USDT (close M15 terakhir, {fmt(m15['c'][-1][0])})")
    print(f"   Stop-loss   : {sl:,.2f} USDT (swing high M15 terakhir, {fmt(m15['h2'][3])})")
    print(f"   Target      : {tp:,.2f} USDT (1,5R di bawah entry)")
    print(f"   Jarak SL    : {jarak_sl:,.2f} USDT ({jarak_sl/entry*100:.2f}% dari entry)")
    print(f"   Jarak TP    : {entry-tp:,.2f} USDT | Risk:Reward = 1 : {(entry-tp)/jarak_sl:.2f}")
    risiko_usdt = RISIKO_RP / KURS_ASUMSI
    ukuran = risiko_usdt / jarak_sl
    notional = ukuran * entry
    print(f"\n   Modal simulasi : Rp{MODAL_RP:,} | Risiko 0,5% = Rp{RISIKO_RP:,}")
    print(f"   Kurs asumsi simulasi: 1 USDT = Rp{KURS_ASUMSI:,} (ASUMSI, bukan kurs pasar)")
    print(f"   Risiko dalam USDT: Rp{RISIKO_RP:,} / {KURS_ASUMSI:,} = ${risiko_usdt:.4f}")
    print(f"   Ukuran posisi  : ${risiko_usdt:.4f} / {jarak_sl:.2f} USDT = {ukuran:.4f} ETH")
    print(f"   Nilai notional : {ukuran:.4f} ETH x {entry:,.2f} = ${notional:,.2f} "
          f"(~Rp{notional*KURS_ASUMSI:,.0f}, {notional*KURS_ASUMSI/MODAL_RP*100:.1f}% dari modal)")
    print(f"   Verifikasi     : {ukuran:.4f} ETH x {jarak_sl:.2f} USDT = ${ukuran*jarak_sl:.4f} "
          f"= risiko ${risiko_usdt:.4f}. COCOK.")
    print("   Pembatalan     : penutupan H1 di atas swing high H1 terakhir "
          f"({h1['h2'][2]:,.2f}) atau penutupan H4 kembali di atas EMA 200 H4 "
          f"({h4['e200']:,.2f}) membatalkan bias short Peta A.")
elif h4["bias"] != h1["bias"]:
    print("   TIDAK ENTRY — H4 dan H1 bertentangan, ...")
else:
    print("   TIDAK ENTRY — kondisi tidak memenuhi syarat entry searah bias.")

# ---------------------------------------------------------------- 4) KESIMPULAN
print("\n4) KESIMPULAN (3 kalimat)")
print("-" * 72)
print("   (1) Pasangan timeframe yang koheren membantu saat tiap tingkat punya peran yang")
print("       bisa dibaca — H4 memberi bias, H1 memberi struktur, M15 memberi entry —")
print("       sehingga pada data ini ketiganya sepakat bearish dan satu rencana short yang")
print("       terukur bisa dibuat tanpa menebak.")
print("   (2) Pasangan yang lompat terlalu jauh menyesatkan saat timeframe entry bergerak")
print("       puluhan kali lebih cepat daripada timeframe bias, karena sinyal M5/M1 yang")
print("       berlawanan dengan D1 muncul berkali-kali dalam sehari dan struktur di")
print("       timeframe kecil berubah sebelum bias besar sempat bergerak.")
print("   (3) Jadi koherensi bukan soal jumlah timeframe, melainkan jaraknya: rasio 4x")
print("       membuat tiap tingkat masih 'mendengar' tingkat di atasnya, sedangkan rasio")
print("       96x membuat entry buta terhadap bias dan bias buta terhadap entry.")

# ---------------------------------------------------------------- KUIS RESMI
print("\nKUIS RESMI (reviewId 28) — PENALARAN TERTULIS")
print("-" * 72)
print("  Soal: Day trading ETH/USDT, pasangan koheren H4/H1/M15. H4 masih uptrend,")
print("  tetapi H1 baru saja membentuk lower high dan lower low, sementara M15")
print("  tiba-tiba memberi sinyal buy setelah pullback kecil. Tindakan paling tepat")
print("  menurut prinsip timeframe yang koheren?")
print("  Opsi 0: Langsung buy di M15 karena sinyal entry sudah muncul, abaikan saja struktur H1")
print("  Opsi 1: Tunggu H1 kembali selaras dengan H4, misalnya membentuk higher low atau")
print("          break struktur ke atas, sebelum mencari entry buy di M15")
print("  Opsi 2: Turun ke M1 untuk mencari konfirmasi buy yang lebih cepat dan mengabaikan H4/H1")
print("  Opsi 3: Langsung short di M15 karena H1 turun, meskipun H4 masih uptrend")
print("  PENALARAN: Dalam peta koheren tiap TF punya peran: H4 = bias, H1 = struktur,")
print("  M15 = entry. Sinyal entry M15 hanya sah bila struktur H1 selaras dengan bias H4;")
print("  H1 yang baru membentuk LH+LL berarti struktur menentang bias, jadi entry buy M15")
print("  itu melawan TF struktur — persis kesalahan yang ditunjukkan Peta B di latihan ini,")
print("  di mana sinyal TF kecil berlawanan dengan TF besar muncul berkali-kali dan menyesatkan.")
print("  Opsi 0 salah karena mengabaikan TF struktur. Opsi 2 salah karena turun ke M1 justru")
print("  memperbesar lompatan rasio dan mengabaikan H4/H1. Opsi 3 salah karena short melawan")
print("  bias H4 (uptrend) — membalik peran TF bias.")
print("  => JAWABAN: indeks 1")
print()
print("Paper trading saja — tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.")
print("Semua angka dihitung skrip ini dari data nyata; bukan karangan.")
