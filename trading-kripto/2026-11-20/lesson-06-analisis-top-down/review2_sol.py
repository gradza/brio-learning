#!/usr/bin/env python3
"""
PUTARAN 2 — Lesson 06: Analisis Top-Down (reviewId 1)
Space: Trading Kripto | Day-1 | 2026-11-20

Analisis + paper trading SOL/USDT (TANPA uang asli), data NYATA Binance.
  1) H4 : bias dari HH/HL atau LH/LL + harga vs EMA 50 & EMA 200 + level batal bias
  2) H1 : 3 zona supply/demand atau S/R, tandai mana yang searah bias H4
  3) M5 : 3 kali harga mendekati zona searah, catat reaksi
          (rejection / false breakout / tembus)
  4) 1 rencana paper trade lengkap searah bias: arah, entry, SL, target
     RR min 1:2, risiko simulasi 0,5%.

Sumber data: https://data-api.binance.vision (mirror resmi Binance;
api.binance.com mengembalikan HTTP 451 dari lokasi ini).
Kurs USD/IDR: https://api.exchangerate-api.com/v4/latest/USD (publik, tanpa key).

CATATAN: Skenario kuis (SOL H4 bullish, M5 tembus demand) adalah soal
HIPOTETIS dan dijawab terpisah di akhir file. Data latihan di bawah ini
adalah data pasar NYATA saat pengerjaan — hasilnya dilaporkan apa adanya,
meski berbeda dari premis soal kuis.
"""
import json
import urllib.request
from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7))
MULAI = datetime.now(WIB)

MIRROR = "https://data-api.binance.vision"
UTAMA = "https://api.binance.com"


def ambil_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Brio-TradingKripto-L6R2"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def ambil_binance(path):
    try:
        return ambil_json(UTAMA + path), UTAMA
    except Exception as e:
        print(f"[info] {UTAMA} gagal ({e}); pakai mirror {MIRROR}")
        return ambil_json(MIRROR + path), MIRROR


def ema(closes, periode):
    k = 2 / (periode + 1)
    hasil = [closes[0]]
    for c in closes[1:]:
        hasil.append(c * k + hasil[-1] * (1 - k))
    return hasil


def swing_points(klines, kiri=3, kanan=3):
    """Swing high/low sederhana (fraktal): ekstrem vs kiri+kanan candle tetangga."""
    highs = [float(k[2]) for k in klines]
    lows = [float(k[3]) for k in klines]
    sh, sl = [], []
    for i in range(kiri, len(klines) - kanan):
        if highs[i] == max(highs[i - kiri:i + kanan + 1]):
            sh.append((i, highs[i]))
        if lows[i] == min(lows[i - kiri:i + kanan + 1]):
            sl.append((i, lows[i]))
    return sh, sl


def fmt_waktu(ms):
    return datetime.fromtimestamp(ms / 1000, WIB).strftime("%d %b %H:%M")


# ---------------------------------------------------------------- data nyata
h4, s_h4 = ambil_binance("/api/v3/klines?symbol=SOLUSDT&interval=4h&limit=250")
h1, s_h1 = ambil_binance("/api/v3/klines?symbol=SOLUSDT&interval=1h&limit=120")
m5, s_m5 = ambil_binance("/api/v3/klines?symbol=SOLUSDT&interval=5m&limit=1000")
ticker, s_tk = ambil_binance("/api/v3/ticker/price?symbol=SOLUSDT")
kurs = ambil_json("https://api.exchangerate-api.com/v4/latest/USD")
usd_idr = float(kurs["rates"]["IDR"])
SELESAI = datetime.now(WIB)

def closes(kl):
    return [float(k[4]) for k in kl]

c_h4 = closes(h4)
ema50_h4 = ema(c_h4, 50)
ema200_h4 = ema(c_h4, 200)
harga = float(ticker["price"])
harga_idr = harga * usd_idr
terakhir_h4 = h4[-1]
SELESAI = datetime.now(WIB)

# ---------------------------------------------------------------- 1) H4 bias
sh4, sl4 = swing_points(h4)
sh4_r = sh4[-4:]   # 4 swing high terakhir
sl4_r = sl4[-4:]   # 4 swing low terakhir
hh = all(sh4_r[i][1] > sh4_r[i - 1][1] for i in range(1, len(sh4_r)))
hl = all(sl4_r[i][1] > sl4_r[i - 1][1] for i in range(1, len(sl4_r)))
lh = all(sh4_r[i][1] < sh4_r[i - 1][1] for i in range(1, len(sh4_r)))
ll = all(sl4_r[i][1] < sl4_r[i - 1][1] for i in range(1, len(sl4_r)))

ema50 = ema50_h4[-1]
ema200 = ema200_h4[-1]
di_atas_ema50 = harga > ema50
di_atas_ema200 = harga > ema200

if hh and hl:
    struktur = "HH / HL (Higher High, Higher Low) — UPTREND"
    bias = "BULLISH (LONG)"
elif lh and ll:
    struktur = "LH / LL (Lower High, Lower Low) — DOWNTREND"
    bias = "BEARISH (SHORT)"
else:
    struktur = "Campuran: swing LOW naik berurutan (HL: " + \
        ", ".join(f"${v:,.2f}" for _, v in sl4_r) + ") TAPI swing HIGH tidak " + \
        "berurutan (" + ", ".join(f"${v:,.2f}" for _, v in sh4_r) + ") — kompresi"
    bias = "BELUM FINAL — lihat penembusan struktur + EMA di bawah"

# Penentu tambahan (jujur dari data): harga vs swing low terakhir + EMA.
# Harga saat ini berada DI BAWAH swing low H4 terakhir -> struktur HL baru saja
# ditembus ke bawah (sinyal LL pertama). Digabung dengan harga di bawah
# EMA 50 & EMA 200 dan EMA 50 < EMA 200 (death-cross zone), bias diputuskan:
strukt_break_bawah = harga < sl4_r[-1][1]   # tembus swing low terakhir
strukt_break_atas = harga > sh4_r[-1][1]    # tembus swing high terakhir
if bias.startswith("BELUM FINAL"):
    if strukt_break_bawah and (not di_atas_ema50) and (not di_atas_ema200):
        bias = "BEARISH (SHORT) — lean, keyakinan sedang"
        struktur += (" | Harga menembus ke bawah swing low terakhir "
                     f"${sl4_r[-1][1]:,.2f} (low candle H4 berjalan "
                     f"${float(terakhir_h4[3]):,.2f}) = LL pertama; "
                     "didukung harga di bawah EMA 50 & EMA 200")
    elif strukt_break_atas and di_atas_ema50 and di_atas_ema200:
        bias = "BULLISH (LONG) — lean, keyakinan sedang"
    else:
        bias = "NETRAL / RANGING — tidak ada bias searah yang kuat"

if bias.startswith("BULLISH"):
    batal = sl4_r[-1][1]
    ket_batal = "swing low H4 terakhir"
elif bias.startswith("BEARISH"):
    batal = sh4_r[-1][1]
    ket_batal = "swing high H4 terakhir"
else:
    batal = None
    ket_batal = "-"

# ---------------------------------------------------------------- 2) H1 zona
sh1, sl1 = swing_points(h1)
# Ambil 3 zona H1 paling relevan: swing high tertinggi, swing low terendah,
# dan swing paling baru — dari 72 candle H1 terakhir.
h1_terkini = h1[-72:]
sh1_r = [p for p in sh1 if p[0] >= len(h1) - 72]
sl1_r = [p for p in sl1 if p[0] >= len(h1) - 72]

zona = []
if sh1_r:
    i, v = max(sh1_r, key=lambda p: p[1])
    zona.append(dict(nama="Z1", jenis="RESISTANCE / SUPPLY", atas=v, bawah=v * 0.995,
                     waktu=fmt_waktu(h1[i][0]), waktu_ms=int(h1[i][0]),
                     ket="swing high H1 tertinggi (72 jam terakhir)"))
if sl1_r:
    i, v = min(sl1_r, key=lambda p: p[1])
    zona.append(dict(nama="Z2", jenis="SUPPORT / DEMAND", atas=v * 1.005, bawah=v,
                     waktu=fmt_waktu(h1[i][0]), waktu_ms=int(h1[i][0]),
                     ket="swing low H1 terendah (72 jam terakhir)"))
# zona ke-3: swing paling baru (high atau low mana pun yang terakhir terjadi).
# Jika itu support TAPI harga sekarang sudah di bawahnya, zona FLIP menjadi
# resistance (ex-support): retest dari bawah adalah setup searah bias bearish.
semua = sorted(sh1_r + sl1_r, key=lambda p: p[0])
if len(semua) >= 2:
    i, v = semua[-1]
    jenis = "RESISTANCE / SUPPLY" if (i, v) in sh1_r else "SUPPORT / DEMAND"
    atas = v * 1.005 if "SUPPORT" in jenis else v
    bawah = v if "SUPPORT" in jenis else v * 0.995
    ket = "swing H1 paling baru"
    if "SUPPORT" in jenis and harga < bawah:
        jenis = "RESISTANCE (ex-support / FLIP)"
        ket = "swing H1 paling baru — support yang SUDAH DITEMBUS ke bawah, kini resistance"
    zona.append(dict(nama="Z3", jenis=jenis, atas=atas, bawah=bawah,
                     waktu=fmt_waktu(h1[i][0]), waktu_ms=int(h1[i][0]), ket=ket))
# jaga-jaga: kalau zona < 3 (data tipis), tambahkan swing high/low terbaru lain
if len(zona) < 3 and len(semua) >= 3:
    i, v = semua[-2]
    jenis = "RESISTANCE / SUPPLY" if (i, v) in sh1_r else "SUPPORT / DEMAND"
    zona.append(dict(nama="Z3b", jenis=jenis, atas=v * 1.005 if "SUPPORT" in jenis else v,
                     bawah=v if "SUPPORT" in jenis else v * 0.995,
                     waktu=fmt_waktu(h1[i][0]), waktu_ms=int(h1[i][0]),
                     ket="swing H1 terbaru kedua"))

for z in zona:
    if bias.startswith("BULLISH"):
        z["searah"] = "SUPPORT" in z["jenis"]
    elif bias.startswith("BEARISH"):
        z["searah"] = "RESISTANCE" in z["jenis"]
    else:
        z["searah"] = False
    z["tengah"] = (z["atas"] + z["bawah"]) / 2

zona_searah = [z for z in zona if z["searah"]]
zona_lawan = [z for z in zona if not z["searah"]]

# ---------------------------------------------------------------- 3) M5: pendekatan ke zona
def klasifikasikan_pendekatan(m5, idx_masuk, zona, arah_long):
    """Lihat 12 candle M5 setelah candle menyentuh zona.
    Long/demand: tembus = close di bawah zona bawah lalu bertahan;
    false breakout = close di bawah zona bawah lalu kembali ke atas;
    rejection = tidak pernah close di bawah zona bawah, harga memantul naik."""
    bawah, atas = zona["bawah"], zona["atas"]
    jendela = m5[idx_masuk:idx_masuk + 13]
    if arah_long:
        pernah_tembus = any(float(k[4]) < bawah for k in jendela)
        akhir_di_atas = float(jendela[-1][4]) >= bawah
        pantul = max(float(k[2]) for k in jendela) >= atas * 1.002
        if pernah_tembus and not akhir_di_atas:
            return "TEMBUS (breakdown: close bertahan di bawah zona)"
        if pernah_tembus and akhir_di_atas:
            return "FALSE BREAKOUT (sempat close di bawah zona, lalu kembali ke atas)"
        return "REJECTION (zona menahan: tidak ada close di bawah zona, harga memantul)"
    else:
        pernah_tembus = any(float(k[4]) > atas for k in jendela)
        akhir_di_bawah = float(jendela[-1][4]) <= atas
        if pernah_tembus and not akhir_di_bawah:
            return "TEMBUS (breakout: close bertahan di atas zona)"
        if pernah_tembus and akhir_di_bawah:
            return "FALSE BREAKOUT (sempat close di atas zona, lalu kembali ke bawah)"
        return "REJECTION (zona menahan: tidak ada close di atas zona, harga terpantul)"

def cari_pendekatan(m5, zona, arah_long, maks=3, sejak_ms=None):
    """Cari candle M5 yang menyentuh zona (low<=atas & low>=bawah*0.998 utk demand;
    high>=bawah & high<=atas*1.002 utk supply). Ambil maks 3 kejadian terbaru.
    Hanya candle SETELAH zona terbentuk (sejak_ms) yang dihitung — menguji zona
    dengan harga sebelum zona itu terbentuk adalah look-ahead dan tidak jujur."""
    kejadian = []
    i = 0
    while i < len(m5) - 13 and len(kejadian) < maks:
        k = m5[i]
        if sejak_ms is not None and int(k[0]) < sejak_ms:
            i += 1
            continue
        low, high = float(k[3]), float(k[2])
        if arah_long:
            sentuh = low <= zona["atas"] and low >= zona["bawah"] * 0.998
        else:
            sentuh = high >= zona["bawah"] and high <= zona["atas"] * 1.002
        if sentuh:
            reaksi = klasifikasikan_pendekatan(m5, i, zona, arah_long)
            kejadian.append(dict(waktu=fmt_waktu(k[0]), reaksi=reaksi,
                                 low=low, high=high, close=float(k[4])))
            i += 13  # lompat agar kejadian tidak tumpang tindih
        else:
            i += 1
    return kejadian

arah_long = bias.startswith("BULLISH")
zona_target = None
pendekatan = []
if zona_searah:
    # pilih zona searah yang paling dekat dengan harga saat ini
    zona_target = min(zona_searah, key=lambda z: abs(z["tengah"] - harga))
    pendekatan = cari_pendekatan(m5, zona_target, arah_long, maks=3,
                                 sejak_ms=zona_target["waktu_ms"])
# kalau pendekatan ke zona searah < 3, lengkapi dari zona searah lain (jujur dicatat)
if len(pendekatan) < 3:
    for z in zona_searah:
        if z is zona_target:
            continue
        tambahan = cari_pendekatan(m5, z, arah_long, maks=3 - len(pendekatan),
                                   sejak_ms=z["waktu_ms"])
        for t in tambahan:
            t["zona"] = z["nama"]
        pendekatan.extend(tambahan)
        if len(pendekatan) >= 3:
            break
for p in pendekatan:
    p.setdefault("zona", zona_target["nama"] if zona_target else "-")

# pendekatan ke zona LAWAN bias (untuk kesimpulan: setup yang ditolak)
pendekatan_lawan = []
if zona_lawan:
    zl = min(zona_lawan, key=lambda z: abs(z["tengah"] - harga))
    pendekatan_lawan = cari_pendekatan(m5, zl, not arah_long, maks=3,
                                       sejak_ms=zl["waktu_ms"])
    for p in pendekatan_lawan:
        p["zona"] = zl["nama"]

# ---------------------------------------------------------------- 4) rencana paper trade
AKUN_RP = 12_000_000
RISIKO_PCT = 0.005
risiko_rp = AKUN_RP * RISIKO_PCT
risiko_usdt = risiko_rp / usd_idr

rencana = None
if zona_target and bias.startswith(("BULLISH", "BEARISH")):
    z = zona_target
    if arah_long:
        entry = z["atas"] * 1.001            # entry sedikit di atas zona demand
        sl = z["bawah"] * 0.997              # SL di bawah zona + buffer
        jarak_sl = entry - sl
        target = entry + 2 * jarak_sl        # RR 1:2
        rr = (target - entry) / jarak_sl
    else:
        entry = z["bawah"] * 0.999
        sl = z["atas"] * 1.003
        jarak_sl = sl - entry
        target = entry - 2 * jarak_sl
        rr = (entry - target) / jarak_sl
    ukuran_sol = risiko_usdt / jarak_sl
    rencana = dict(entry=entry, sl=sl, target=target, jarak_sl=jarak_sl,
                   rr=rr, ukuran_sol=ukuran_sol,
                   notional_usdt=ukuran_sol * entry)

# ---------------------------------------------------------------- susun laporan
B = []
B.append("=" * 72)
B.append("PUTARAN 2 — LESSON 06: ANALISIS TOP-DOWN (reviewId 1)")
B.append("Space Trading Kripto | Day-1 | 2026-11-20 | PAPER SAJA (tanpa uang asli)")
B.append(f"Waktu pengerjaan (WIB): {MULAI:%Y-%m-%d %H:%M:%S} s.d. {SELESAI:%H:%M:%S}")
B.append("=" * 72)
B.append("")
B.append("SUMBER DATA (nyata, dicatat jujur):")
B.append(f"  - SOL/USDT H4 (250 candle) : {s_h4}/api/v3/klines")
B.append(f"  - SOL/USDT H1 (120 candle) : {s_h1}/api/v3/klines")
B.append(f"  - SOL/USDT M5 (1000 candle) : {s_m5}/api/v3/klines")
B.append("    (api.binance.com mengembalikan HTTP 451 dari lokasi ini,")
B.append("     dipakai mirror resmi data-api.binance.vision)")
B.append(f"  - Ticker SOL/USDT : {s_tk}/api/v3/ticker/price")
B.append(f"  - Kurs USD/IDR : api.exchangerate-api.com — 1 USD = Rp{usd_idr:,.2f} ({kurs.get('date')})")
B.append(f"  - Harga SOL/USDT saat ini: ${harga:,.2f} (setara Rp{harga_idr:,.0f})")
B.append(f"  - H4 berjalan: O ${float(terakhir_h4[1]):,.2f} / H ${float(terakhir_h4[2]):,.2f} / "
         f"L ${float(terakhir_h4[3]):,.2f} / C ${float(terakhir_h4[4]):,.2f}")
B.append("")
B.append("-" * 72)
B.append("1) H4 — BIAS")
B.append("-" * 72)
B.append(f"  4 swing high H4 terakhir: {', '.join(f'${v:,.2f}' for _, v in sh4_r)}")
B.append(f"  4 swing low  H4 terakhir: {', '.join(f'${v:,.2f}' for _, v in sl4_r)}")
B.append(f"  Struktur: {struktur}")
B.append(f"  EMA 50  (H4): ${ema50:,.2f}  -> harga {'DI ATAS' if di_atas_ema50 else 'DI BAWAH'} EMA 50")
B.append(f"  EMA 200 (H4): ${ema200:,.2f}  -> harga {'DI ATAS' if di_atas_ema200 else 'DI BAWAH'} EMA 200")
B.append(f"  EMA 50 {'di atas' if ema50 > ema200 else 'di bawah'} EMA 200 "
         f"({'golden-cross zone' if ema50 > ema200 else 'death-cross zone'})")
B.append(f"  BIAS H4: {bias}")
if batal is not None:
    B.append(f"  LEVEL PEMBATAL BIAS: ${batal:,.2f} ({ket_batal}) — "
             f"{'close H4 di bawah level ini membatalkan bias bullish' if arah_long else 'close H4 di atas level ini membatalkan bias bearish'}")
else:
    B.append("  LEVEL PEMBATAL BIAS: tidak ada (bias netral — tunggu struktur baru)")
B.append("")
B.append("-" * 72)
B.append("2) H1 — 3 ZONA SUPPLY/DEMAND / S/R")
B.append("-" * 72)
for z in zona:
    tag = "SEARAH bias H4" if z["searah"] else "MELAWAN bias H4"
    B.append(f"  {z['nama']}: {z['jenis']}  ${z['bawah']:,.2f} - ${z['atas']:,.2f} "
             f"(tengah ${z['tengah']:,.2f})")
    B.append(f"         terbentuk {z['waktu']} WIB — {z['ket']}  [{tag}]")
zona_harga = [z for z in zona if z["bawah"] <= harga <= z["atas"]]
if zona_harga:
    z0 = zona_harga[0]
    B.append(f"  Harga saat ini ${harga:,.2f} berada DI DALAM zona {z0['nama']} "
             f"({z0['jenis']} ${z0['bawah']:,.2f}-${z0['atas']:,.2f}) — sedang menguji zona itu")
elif zona and harga > max(z["atas"] for z in zona):
    B.append(f"  Harga saat ini ${harga:,.2f} berada di atas semua zona di atas")
else:
    B.append(f"  Harga saat ini ${harga:,.2f} berada di antara zona-zona di atas")
B.append("")
B.append("-" * 72)
B.append("3) M5 — PENDEKATAN KE ZONA SEARAH BIAS H4")
B.append("-" * 72)
if zona_target:
    B.append(f"  Zona acuan: {zona_target['nama']} ({zona_target['jenis']}) "
             f"${zona_target['bawah']:,.2f} - ${zona_target['atas']:,.2f}")
    if pendekatan:
        for i, p in enumerate(pendekatan, 1):
            B.append(f"  Pendekatan {i} ({p['zona']}, {p['waktu']} WIB): "
                     f"low ${p['low']:,.2f} / high ${p['high']:,.2f} / close ${p['close']:,.2f}")
            B.append(f"     Reaksi: {p['reaksi']}")
        if len(pendekatan) < 3:
            B.append(f"  (Hanya {len(pendekatan)} pendekatan ditemukan dalam 1000 candle M5 "
                     f"setelah zona terbentuk ({zona_target['waktu']} WIB) — "
                     "dilaporkan apa adanya, tidak dikarang.)")
    else:
        B.append("  TIDAK ditemukan pendekatan M5 ke zona searah dalam 1000 candle terakhir")
        B.append("  (harga belum menguji ulang zona — rencana entry limit tetap menunggu).")
else:
    B.append("  Tidak ada zona searah bias H4 (bias netral) — tidak ada pendekatan yang dicatat.")
if pendekatan_lawan:
    B.append("")
    B.append("  Pendekatan ke zona LAWAN bias (dicatat untuk kesimpulan penolakan):")
    for i, p in enumerate(pendekatan_lawan, 1):
        B.append(f"  Lawan {i} ({p['zona']}, {p['waktu']} WIB): {p['reaksi']}")
B.append("")
B.append("-" * 72)
B.append("4) RENCANA PAPER TRADE (searah bias H4, risiko simulasi 0,5%)")
B.append("-" * 72)
if rencana:
    arah_txt = "LONG" if arah_long else "SHORT"
    B.append(f"  Arah          : {arah_txt} (searah bias H4: {bias})")
    B.append(f"  Entry         : ${rencana['entry']:,.2f} (limit di tepi zona {zona_target['nama']})")
    B.append(f"  Stop Loss     : ${rencana['sl']:,.2f} (di luar zona + buffer 0,3%)")
    B.append(f"  Target        : ${rencana['target']:,.2f}")
    B.append(f"  Jarak SL      : ${rencana['jarak_sl']:,.2f} | Jarak target: "
             f"${abs(rencana['target'] - rencana['entry']):,.2f}")
    B.append(f"  Risk:Reward   : 1 : {rencana['rr']:.1f} (>= 1:2 TERPENUHI)")
    B.append(f"  Akun paper    : Rp{AKUN_RP:,} | risiko 0,5% = Rp{risiko_rp:,.0f} = ${risiko_usdt:,.2f}")
    B.append(f"  Ukuran posisi : ${risiko_usdt:,.2f} / ${rencana['jarak_sl']:,.2f} = {rencana['ukuran_sol']:.4f} SOL")
    B.append(f"  Nilai posisi  : {rencana['ukuran_sol']:.4f} x ${rencana['entry']:,.2f} = ${rencana['notional_usdt']:,.2f}")
    B.append(f"  Rugi jika SL kena : ${risiko_usdt:,.2f} (0,5% akun) | "
             f"Untung jika target kena: ${2 * risiko_usdt:,.2f} (1,0% akun)")
    zona_di_tengah = [z for z in zona_lawan
                      if min(rencana['entry'], rencana['target']) <= z['tengah'] <= max(rencana['entry'], rencana['target'])]
    if zona_di_tengah:
        for z in zona_di_tengah:
            B.append(f"  CATATAN: target ${rencana['target']:,.2f} berada di seberang zona {z['nama']} "
                     f"({z['jenis']} ${z['bawah']:,.2f}-${z['atas']:,.2f}) — rencana ini butuh "
                     f"zona itu ditembus. Bila {z['nama']} menahan, trade kemungkinan gagal "
                     f"atau perlu manajemen (bukan alasan memindah SL).")
    n_tembus = sum(1 for p in pendekatan if p["reaksi"].startswith("TEMBUS"))
    jam_tembus = ", ".join(p["waktu"] for p in pendekatan if p["reaksi"].startswith("TEMBUS"))
    B.append(f"  Syarat eksekusi: entry HANYA bila M5 menunjukkan rejection di zona "
             f"(sumbu atas + close kembali di bawah ${zona_target['bawah']:,.2f}). "
             f"Zona ini sudah ditembus ke atas {n_tembus}x hari ini ({jam_tembus} WIB, "
             f"lihat bag. 3) — zona tidak murni, jadi tidak ada entry buta; bila harga "
             f"tembus ke atas ${zona_target['atas']:,.2f} dan bertahan, rencana batal.")
    B.append("  Status: PAPER SAJA — order TIDAK dikirim ke exchange mana pun.")
else:
    B.append("  TIDAK ADA rencana trade: bias H4 netral atau tidak ada zona searah.")
    B.append("  Keputusan: MENUNGGU (no-trade adalah posisi yang valid).")
B.append("")
B.append("-" * 72)
B.append("KESIMPULAN")
B.append("-" * 72)
if pendekatan_lawan:
    B.append(f"  Setup LTF yang DITOLAK: pendekatan M5 ke zona {pendekatan_lawan[0]['zona']} "
             f"(zona melawan bias H4). Reaksi terakhir di sana: {pendekatan_lawan[0]['reaksi']}.")
    B.append("  Sekalipun reaksinya terlihat 'bersih', setup melawan bias H4 ditolak")
    B.append("  karena trading melawan tren H4 berarti melawan arah dominan — probabilitas")
    B.append("  dan RR-nya kalah dibanding setup searah, dan satu rejection di M5 tidak")
    B.append("  membatalkan struktur H4.")
else:
    B.append("  Tidak tercatat pendekatan ke zona lawan bias dalam window M5 yang dipindai;")
    B.append("  prinsip yang dipakai: setup M5 apa pun yang melawan bias H4 tetap ditolak.")
if batal is not None:
    B.append(f"  Rencana DIBATALKAN dan menunggu bila: close H4 {'di bawah' if arah_long else 'di atas'} "
             f"${batal:,.2f} (level pembatal bias), atau M5 "
             f"{'menembus zona ' + zona_target['nama'] + ' ke bawah dengan candle besar lalu membentuk LH/LL' if arah_long else 'merebut kembali (reclaim) zona ' + zona_target['nama'] + ' ke atas dengan candle besar lalu membentuk HH/HL'}, "
             f"atau harga tidak pernah kembali menguji zona entry (tidak ada entry = tidak ada trade).")
    B.append("  Selama pembatalan belum terjadi, rencana tetap berlaku sebagai limit order paper;")
    B.append("  tidak memaksakan entry di tengah jalan (chasing) hanya karena takut ketinggalan.")
else:
    B.append("  Rencana dibatalkan bila struktur H4 membentuk bias baru yang berlawanan;")
    B.append("  sampai saat itu: menunggu, bukan memaksakan entry.")
B.append("")
B.append("-" * 72)
B.append("KUIS PUTARAN 2 — SOAL HIPOTETIS (terpisah dari data nyata di atas)")
B.append("-" * 72)
B.append("  Soal : SOL H4 HH/HL di atas EMA 200 (bullish), H1 zona demand searah,")
B.append("         tapi M5 menembus zona demand dengan candle besar dan mulai LH/LL.")
B.append("         Langkah tepat?")
B.append("  Jawab: BATALKAN rencana long, tunggu konfirmasi baru di H1/M5,")
B.append("         jangan memaksakan entry.")
B.append("  JAWABAN: opsi indeks 2")
B.append("  Alasan: penembusan M5 + LH/LL berarti konfirmasi LTF gagal — premis entry")
B.append("  (demand menahan) sudah tidak berlaku. Bias H4 boleh tetap bullish, tapi")
B.append("  tanpa pemicu LTF yang valid tidak ada trade; menunggu konfirmasi baru")
B.append("  (mis. demand baru / reclaim zona) lebih murah daripada memaksakan entry")
B.append("  melawan bukti terbaru.")
B.append("")
B.append("=" * 72)
B.append("Selesai. Paper saja — tidak ada uang asli, tidak ada order nyata.")
B.append("=" * 72)

teks = "\n".join(B)
print(teks)
with open("review2_hasil.txt", "w", encoding="utf-8") as f:
    f.write(teks + "\n")
print("\n[tersimpan] review2_hasil.txt")
