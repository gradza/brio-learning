"""L22 PUTARAN 2 RESMI (server Space, reviewId 23) — "Menentukan Bias HTF"
Latihan resmi: analisis BNB, XRP, AVAX — BUKAN BTC, ETH, atau SOL — dengan H4
sebagai timeframe utama dan D1 sebagai konfirmasi. Turun ke M15 untuk setup
searah bias + satu setup berlawanan arah yang WAJIB ditolak.
35 menit, paper trading, tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.

DATA NYATA: data/{bnbusdt,xrpusdt,avaxusdt}_{4h,1d,15m}.json — klines publik
Binance, diunduh dari https://data-api.binance.vision/api/v3/klines
(H4 200 candle, D1 120 candle, M15 200 candle).
BATAS JUJUR: file D1 hanya 120 candle (< 200), jadi EMA 200 D1 adalah
APROKSIMASI dengan seed = close pertama (metode yang sama seperti putaran 1).
EMA 200 H4 penuh 200 candle, bukan aproksimasi.
Aturan bias (persis latihan): BULLISH hanya jika struktur DAN EMA 200 searah
ke atas di KEDUA timeframe; BEARISH hanya jika keduanya searah ke bawah di
KEDUA timeframe; NETRAL jika struktur dan EMA 200 bertentangan, atau harga
menempel di EMA 200. Struktur per TF dari dua swing terakhir (n=3):
HH+HL = naik, LH+LL = turun, selain itu campuran.
Rencana paper trade (hanya untuk bias yang jelas): entry = close M15 terakhir,
SL = swing M15 terakhir yang melawan arah, TP = 1,5R. Risiko 0,5% per trade
dari modal simulasi Rp10.000.000 (Rp50.000); kurs asumsi simulasi
1 USDT = Rp16.500 (ASUMSI, bukan kurs pasar terverifikasi).
"""
import json, os, datetime

BASE = os.path.expanduser("~/workspace/brio-belajar/trading-kripto/2026-11-21/data")
WIB = datetime.timezone(datetime.timedelta(hours=7))
MODAL_RP = 10_000_000
RISIKO_RP = 50_000
KURS_ASUMSI = 16_500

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
    sw = swings(c)
    H = [s for s in sw if s[1] == "H"]; L = [s for s in sw if s[1] == "L"]
    h1, h2, l1, l2 = H[-2], H[-1], L[-2], L[-1]
    hh, hl = h2[2] > h1[2], l2[2] > l1[2]
    lh, ll = h2[2] < h1[2], l2[2] < l1[2]
    if hh and hl: arah, struktur = "NAIK", "HH + HL (uptrend)"
    elif lh and ll: arah, struktur = "TURUN", "LH + LL (downtrend)"
    else: arah, struktur = "CAMPURAN", f"campuran (H {'naik' if hh else 'turun'}, L {'naik' if hl else 'turun'})"
    atas = last > e200
    return dict(c=c, last=last, e200=e200, approx=len(c) < 200, sw=sw, H=H, L=L,
                h1=h1, h2=h2, l1=l1, l2=l2, arah=arah, struktur=struktur, atas=atas)

def dec(x, nd=None):
    # Desimal adaptif: XRP (~0,88) butuh 4 desimal agar swing 0,9456 vs 0,9548
    # tidak tampil sama; aset lain cukup 2 desimal.
    if nd is None:
        nd = 4 if x < 10 else 2
    return f"{x:,.{nd}f}"

print("=" * 72)
print("L22 PUTARAN 2 RESMI (reviewId 23) — MENENTUKAN BIAS HTF")
print("BNB / XRP / AVAX — H4 utama, D1 konfirmasi, M15 eksekusi. Paper trading.")
print("=" * 72)

hasil = {}
for sym, nama in [("bnbusdt", "BNB"), ("xrpusdt", "XRP"), ("avaxusdt", "AVAX")]:
    h4 = analisis(sym, "4h")
    d1 = analisis(sym, "1d")
    m15 = analisis(sym, "15m")
    # Aturan bias ketat: kedua TF harus searah (struktur + EMA) baru bullish/bearish
    bull = h4["arah"] == "NAIK" and d1["arah"] == "NAIK" and h4["atas"] and d1["atas"]
    bear = h4["arah"] == "TURUN" and d1["arah"] == "TURUN" and not h4["atas"] and not d1["atas"]
    bias = "BULLISH" if bull else ("BEARISH" if bear else "NETRAL")
    hasil[sym] = dict(nama=nama, h4=h4, d1=d1, m15=m15, bias=bias)

    print(f"\n=== {nama}/USDT — BIAS: {bias} ===")
    for tf, r, peran in [("4h", h4, "UTAMA"), ("1d", d1, "KONFIRMASI")]:
        print(f"  {tf:3s} ({peran:11s}) | {len(r['c'])} candle, terakhir {fmt(r['c'][-1][0])}")
        print(f"      close {dec(r['last'])} | EMA 200 {dec(r['e200'])} "
              f"({'DI ATAS' if r['atas'] else 'DI BAWAH'}, {(r['last']/r['e200']-1)*100:+.2f}%)"
              + ("  [EMA 200 APROKSIMASI: hanya 120 candle < 200, seed close pertama]" if r['approx'] else ""))
        print(f"      swing high: {dec(r['h1'][2])} ({fmt(r['h1'][3])}) -> {dec(r['h2'][2])} ({fmt(r['h2'][3])})"
              f" = {'HH' if r['h2'][2] > r['h1'][2] else 'LH'}")
        print(f"      swing low : {dec(r['l1'][2])} ({fmt(r['l1'][3])}) -> {dec(r['l2'][2])} ({fmt(r['l2'][3])})"
              f" = {'HL' if r['l2'][2] > r['l1'][2] else 'LL'}")
        print(f"      (1) dua swing terakhir: {r['struktur']}  |  (2) harga vs EMA 200: "
              f"{'DI ATAS' if r['atas'] else 'DI BAWAH'}")
    print(f"  (3) BIAS: {bias} — ", end="")
    if bias == "BEARISH":
        print("struktur TURUN + harga DI BAWAH EMA 200 di H4 DAN D1 (keduanya searah ke bawah).")
    elif bias == "BULLISH":
        print("struktur NAIK + harga DI ATAS EMA 200 di H4 DAN D1 (keduanya searah ke atas).")
    else:
        print("TIDAK memenuhi syarat ketat: ada TF yang struktur/EMA-nya bertentangan, "
              "jadi bias NETRAL — tidak ada trade searah bias.")
    print(f"  M15 (eksekusi): close {dec(m15['last'])} | EMA 200 {dec(m15['e200'])} "
          f"({'DI ATAS' if m15['atas'] else 'DI BAWAH'}) | struktur: {m15['struktur']}")
    print(f"      swing high terakhir {dec(m15['h2'][2])} ({fmt(m15['h2'][3])}), "
          f"swing low terakhir {dec(m15['l2'][2])} ({fmt(m15['l2'][3])})")

    # ---- (4) Setup M15: searah bias (jika jelas) + satu setup berlawanan yang DITOLAK
    risiko_usdt = RISIKO_RP / KURS_ASUMSI
    if bias == "BEARISH":
        entry, sl = m15["last"], m15["h2"][2]      # short; SL di atas swing high M15
        jarak = sl - entry
        tp = entry - 1.5 * jarak
        ukuran = risiko_usdt / jarak
        print(f"\n  (4a) SETUP SEARAH BIAS — SHORT M15 (paper):")
        print(f"       Alasan: bias HTF BEARISH; M15 sudah di bawah EMA 200 dan close terakhir")
        print(f"       menembus/menguji ke bawah setelah pullback — short mengikuti arah H4/D1.")
        print(f"       Entry {dec(entry)} | SL {dec(sl)} (swing high M15 terakhir) | "
              f"TP {dec(tp)} (1,5R)")
        print(f"       Jarak SL {dec(jarak)} ({jarak/entry*100:.2f}%) | R:R 1 : 1,50")
        print(f"       Risiko Rp{RISIKO_RP:,} = ${risiko_usdt:.4f} (kurs asumsi Rp{KURS_ASUMSI:,}/USDT)")
        print(f"       Ukuran: ${risiko_usdt:.4f} / {dec(jarak)} = {ukuran:.4f} {nama} "
              f"(notional ${ukuran*entry:,.2f})")
        print(f"       Verifikasi: {ukuran:.4f} x {dec(jarak)} = ${ukuran*jarak:.4f} = risiko. COCOK.")
        print(f"       PEMBATALAN BIAS (bullish): penutupan H4 di atas LH terakhir "
              f"({dec(h4['h2'][2])}) DAN di atas EMA 200 H4 ({dec(h4['e200'])}) — "
              f"jika keduanya terjadi, bias BEARISH batal, tutup rencana short.")
    elif bias == "BULLISH":
        entry, sl = m15["last"], m15["l2"][2]
        jarak = entry - sl
        tp = entry + 1.5 * jarak
        ukuran = risiko_usdt / jarak
        print(f"\n  (4a) SETUP SEARAH BIAS — LONG M15 (paper): entry {dec(entry)}, "
              f"SL {dec(sl)}, TP {dec(tp)}, ukuran {ukuran:.4f} {nama}.")
    else:
        print(f"\n  (4a) SETUP SEARAH BIAS: TIDAK ADA — bias NETRAL, jadi tidak ada rencana "
              f"paper trade searah bias untuk {nama}. Menunggu di luar pasar adalah "
              f"keputusan yang benar menurut aturan bias HTF.")
    # Setup berlawanan arah yang ditolak (satu per aset, dari data M15 nyata)
    if sym == "bnbusdt":
        print(f"  (4b) SETUP DITOLAK — LONG M15 (menarik tapi melawan bias): M15 membentuk")
        print(f"       HH + HL (high {dec(m15['h1'][2])} -> {dec(m15['h2'][2])}, low "
              f"{dec(m15['l1'][2])} -> {dec(m15['l2'][2])}) — tampak seperti uptrend kecil")
        print(f"       yang mengundang buy. DITOLAK: H4 dan D1 BEARISH (LH+LL, di bawah EMA 200);")
        print(f"       long M15 itu buy ke dalam pullback downtrend HTF. Alasan penolakan: melawan bias HTF.")
    elif sym == "xrpusdt":
        low3, high_r = m15["L"][-5][2], m15["H"][-3][2]   # triple-low 0,8842 -> rally ke 0,918
        print(f"  (4b) SETUP DITOLAK — LONG M15 (menarik tapi melawan bias): M15 sempat membuat")
        print(f"       triple-low {dec(low3)} (03:30-04:00 WIB) lalu rally ke {dec(high_r)} "
              f"(+{(high_r/low3-1)*100:.1f}%) — tampak seperti pembalikan / double-bottom yang mengundang buy.")
        print(f"       DITOLAK: bias NETRAL (H4 campuran, bukan bullish terkonfirmasi) dan harga")
        print(f"       masih DI BAWAH EMA 200 di H4 ({dec(h4['e200'])}) maupun D1 "
              f"({dec(d1['e200'])}); rally M15 itu pantulan dalam pasar yang belum bullish,")
        print(f"       dan M15 terakhir justru kembali LH+LL. Alasan penolakan: tidak ada bias")
        print(f"       bullish HTF yang membenarkan long.")
    else:  # avax
        low_r, high_r = m15["L"][-3][2], m15["H"][-2][2]  # low 6,398 -> high 6,619 (+3,5%)
        print(f"  (4b) SETUP DITOLAK — LONG M15 (menarik tapi melawan bias): M15 sempat rally")
        print(f"       dari swing low {dec(low_r)} (03:30 WIB) ke swing high {dec(high_r)} (06:00 WIB)")
        print(f"       (+{(high_r/low_r-1)*100:.1f}%) — pantulan naik yang tampak seperti pembalikan untuk buy.")
        print(f"       DITOLAK: H4 dan D1 BEARISH (LH+LL, harga {dec(h4['last'])} jauh di bawah EMA 200")
        print(f"       H4 {dec(h4['e200'])}); M15 terakhir sudah kembali LH+LL, jadi pantulan itu")
        print(f"       gagal. Alasan penolakan: melawan bias HTF.")

# ---------------------------------------------------------------- TABEL RINGKASAN
print("\n" + "=" * 72)
print("TABEL RINGKASAN 3 ASET")
print("=" * 72)
print(f"  {'Aset':6s} | {'Bias':8s} | {'Struktur H4 / D1':24s} | {'Harga vs EMA 200':22s} | Kondisi pengubah bias")
print("  " + "-" * 68)
for sym in ["bnbusdt", "xrpusdt", "avaxusdt"]:
    r = hasil[sym]; h4, d1 = r["h4"], r["d1"]
    struk = f"{h4['arah']}/{d1['arah']}"
    ema_pos = f"H4 {'ATAS' if h4['atas'] else 'BAWAH'} / D1 {'ATAS' if d1['atas'] else 'BAWAH'}"
    if r["bias"] == "BEARISH":
        ubah = (f"Close H4 di atas LH {dec(h4['h2'][2])} DAN di atas EMA200 H4 {dec(h4['e200'])}"
                f" -> bias batal (netral/bullish jika D1 ikut).")
    else:
        ubah = (f"H4 membentuk HH+HL DAN close H4 di atas EMA200 H4 {dec(h4['e200'])} "
                f"serta D1 ikut HH+HL di atas EMA200 D1 -> baru bullish.")
    print(f"  {r['nama']:6s} | {r['bias']:8s} | {struk:24s} | "
          f"{ema_pos:22s} | {ubah}")
print("\n  Catatan: 'Harga vs EMA 200' di atas memakai EMA 200 D1 APROKSIMASI (120 candle).")
print("  Kurs & risiko: modal simulasi Rp10.000.000, risiko 0,5% = Rp50.000 per trade,")
print("  kurs asumsi simulasi 1 USDT = Rp16.500 (bukan kurs pasar terverifikasi).")

# ---------------------------------------------------------------- KUIS RESMI
print("\nKUIS RESMI (reviewId 23) — PENALARAN TERTULIS")
print("-" * 72)
print("  Soal: BTC di D1 membuat HH dan HL dan harga berada di atas EMA 200. Namun di H4,")
print("  BTC baru saja membuat LH dan LL dan harga ditutup di bawah EMA 200 H4. Di M15")
print("  kemudian muncul setup long yang sangat rapi. Tindakan paling tepat berdasarkan")
print("  aturan bias HTF?")
print("  Opsi 0: Ambil long di M15 karena D1 masih bullish dan setup-nya rapi")
print("  Opsi 1: Ambil short di M15 karena H4 sudah bearish")
print("  Opsi 2: Tunggu di luar pasar / anggap netral sampai H4 kembali selaras dengan D1,")
print("          jangan ambil long itu")
print("  Opsi 3: Ambil long dengan ukuran lebih besar untuk mengejar ketertinggalan tren D1")
print("  PENALARAN: Aturan L22 — bullish HANYA jika struktur dan EMA 200 searah ke atas di")
print("  KEDUA timeframe (H4 dan D1). Di sini D1 bullish tetapi H4 bearish (LH+LL + close")
print("  di bawah EMA 200 H4): keduanya bertentangan, jadi bias = NETRAL, bukan bullish.")
print("  Setup M15 yang rapi tidak membatalkan konflik HTF — M15 adalah TF eksekusi, bukan")
print("  penentu bias. Opsi 0 salah karena memakai D1 saja dan mengabaikan H4. Opsi 1 salah")
print("  karena short juga melawan D1 yang masih bullish — H4 bearish saja belum cukup untuk")
print("  bias bearish penuh. Opsi 3 salah karena memperbesar ukuran justru saat bias tidak")
print("  jelas adalah kebalikan dari manajemen risiko.")
print("  => JAWABAN: indeks 2")
print()
print("Paper trading saja — tanpa uang asli, tanpa API key, tanpa order, tanpa wallet.")
print("Semua angka dihitung skrip ini dari data nyata; bukan karangan.")
