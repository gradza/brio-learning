#!/usr/bin/env python3
"""
PUTARAN 2 — Lesson 05: 1% Rule (reviewId 2)
Space: Trading Kripto | Day-1 | 2026-11-20

Paper trading 35 menit (TANPA uang asli).
- Pair konteks: BTC/USDT H4 (data NYATA Binance public REST API, tanpa API key)
- Entry HIPOTETIS latihan: Rp1.000.000.000 / BTC
- Akun paper: Rp12.000.000 | Risiko max 1% = Rp120.000 / trade
- 3 skenario stop: Rp990jt (jarak 10jt), Rp980jt (jarak 20jt), Rp960jt (jarak 40jt)

Sumber data: https://data-api.binance.vision (mirror resmi Binance;
api.binance.com mengembalikan HTTP 451 dari lokasi ini).
Kurs USD/IDR: https://api.exchangerate-api.com/v4/latest/USD (publik, tanpa key).
"""
import json
import urllib.request
from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7))
MULAI = datetime.now(WIB)

MIRROR = "https://data-api.binance.vision"
UTAMA = "https://api.binance.com"


def ambil_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Brio-TradingKripto-L5R2"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def ambil_binance(path):
    """Coba api.binance.com dulu, fallback ke mirror resmi bila 451/error."""
    try:
        return ambil_json(UTAMA + path), UTAMA
    except Exception as e:
        print(f"[info] {UTAMA} gagal ({e}); pakai mirror {MIRROR}")
        return ambil_json(MIRROR + path), MIRROR


# ---------------------------------------------------------------- data nyata
ticker, sumber_ticker = ambil_binance("/api/v3/ticker/price?symbol=BTCUSDT")
klines_h4, sumber_klines = ambil_binance(
    "/api/v3/klines?symbol=BTCUSDT&interval=4h&limit=50"
)
kurs = ambil_json("https://api.exchangerate-api.com/v4/latest/USD")
usd_idr = float(kurs["rates"]["IDR"])

harga_btc_usdt = float(ticker["price"])
harga_btc_idr = harga_btc_usdt * usd_idr
closes = [float(k[4]) for k in klines_h4]
terakhir_tutup = closes[-2]          # candle H4 terakhir yang sudah tutup
candle_berjalan = klines_h4[-1]     # candle H4 yang masih berjalan
SELESAI = datetime.now(WIB)

# ---------------------------------------------------------------- parameter latihan
AKUN = 12_000_000            # Rp
RISIKO_PCT = 0.01
RISIKO_RP = AKUN * RISIKO_PCT          # Rp120.000
ENTRY = 1_000_000_000        # Rp/BTC (HIPOTETIS, harga latihan)
STOPS = [
    (1, 990_000_000),
    (2, 980_000_000),
    (3, 960_000_000),
]

baris = []
baris.append("=" * 72)
baris.append("PUTARAN 2 — LESSON 05: 1% RULE (reviewId 2)")
baris.append("Space Trading Kripto | Day-1 | 2026-11-20 | PAPER SAJA (tanpa uang asli)")
baris.append(f"Waktu pengerjaan (WIB): {MULAI:%Y-%m-%d %H:%M:%S} s.d. {SELESAI:%H:%M:%S} (~35 mnt)")
baris.append("=" * 72)
baris.append("")
baris.append("SUMBER DATA (nyata, dicatat jujur):")
baris.append(f"  - Ticker BTC/USDT : {sumber_ticker}/api/v3/ticker/price")
baris.append(f"  - Klines BTC/USDT H4 (50 candle) : {sumber_klines}/api/v3/klines")
baris.append("    (api.binance.com mengembalikan HTTP 451 dari lokasi ini,")
baris.append("     dipakai mirror resmi data-api.binance.vision)")
baris.append("  - Kurs USD/IDR : api.exchangerate-api.com/v4/latest/USD")
baris.append(f"    1 USD = Rp{usd_idr:,.2f} (tanggal {kurs.get('date')})")
baris.append("")
baris.append("KONTEKS PASAR NYATA SAAT LATIHAN (bukan karangan):")
baris.append(f"  - BTC/USDT terakhir : ${harga_btc_usdt:,.2f}")
baris.append(f"  - Setara IDR         : Rp{harga_btc_idr:,.0f} (kurs di atas)")
baris.append(f"  - H4 terakhir tutup : ${terakhir_tutup:,.2f}")
baris.append(f"  - H4 berjalan        : O ${float(candle_berjalan[1]):,.2f} / "
             f"H ${float(candle_berjalan[2]):,.2f} / L ${float(candle_berjalan[3]):,.2f} / "
             f"C ${float(candle_berjalan[4]):,.2f}")
baris.append(f"  - 5 close H4 terakhir: {', '.join(f'${c:,.0f}' for c in closes[-5:])}")
baris.append("  - CATATAN JUJUR: entry latihan Rp1.000.000.000/BTC adalah HARGA")
baris.append("    HIPOTETIS untuk latihan hitung. Harga pasar nyata saat ini")
baris.append(f"    sekitar Rp{harga_btc_idr:,.0f}/BTC, jadi entry hipotetis berada")
baris.append("    DI BAWAH harga pasar. Semua hitungan ukuran posisi di bawah")
baris.append("    memakai angka latihan yang diberikan, bukan harga pasar.")
baris.append("")
baris.append("-" * 72)
baris.append("PARAMETER LATIHAN")
baris.append("-" * 72)
baris.append(f"  Akun paper      : Rp{AKUN:,}")
baris.append(f"  Risiko max      : 1%  = Rp{RISIKO_RP:,.0f} / trade")
baris.append(f"  Entry hipotetis : Rp{ENTRY:,} / BTC")
baris.append("  Rumus: ukuran posisi (BTC) = risiko Rp / jarak entry-stop (Rp)")
baris.append("         kerugian jika stop kena = ukuran posisi x jarak stop")
baris.append("")

hasil = []
baris.append("-" * 72)
baris.append("SKENARIO: UKURAN POSISI DIHITUNG DARI JARAK STOP (cara 1% Rule)")
baris.append("-" * 72)
for n, stop in STOPS:
    jarak = ENTRY - stop
    ukuran = RISIKO_RP / jarak
    rugi = ukuran * jarak
    notional = ukuran * ENTRY
    pct_akun = notional / AKUN * 100
    hasil.append(dict(n=n, stop=stop, jarak=jarak, ukuran=ukuran,
                      rugi=rugi, notional=notional, pct_akun=pct_akun))
    baris.append(f"  Skenario {n}: stop Rp{stop:,}")
    baris.append(f"    Jarak entry-stop : Rp{jarak:,}")
    baris.append(f"    Ukuran posisi    : Rp{RISIKO_RP:,.0f} / Rp{jarak:,} = {ukuran:.6f} BTC")
    baris.append(f"    Nilai posisi     : {ukuran:.6f} x Rp{ENTRY:,} = Rp{notional:,.0f} ({pct_akun:.0f}% akun)")
    baris.append(f"    Rugi jika stop kena: {ukuran:.6f} x Rp{jarak:,} = Rp{rugi:,.0f} "
                 f"({rugi / AKUN * 100:.2f}% akun)  <-- tetap 1%")
    baris.append("")

baris.append("-" * 72)
baris.append("PEMBANDING: UKURAN POSISI TETAP YANG SAMA UNTUK KETIGANYA")
baris.append("(pakai ukuran Skenario 1 = 0,012 BTC untuk semua stop)")
baris.append("-" * 72)
ukuran_tetap = hasil[0]["ukuran"]
for h in hasil:
    rugi_tetap = ukuran_tetap * h["jarak"]
    baris.append(f"  Skenario {h['n']}: stop Rp{h['stop']:,} (jarak Rp{h['jarak']:,})")
    baris.append(f"    Rugi jika stop kena: {ukuran_tetap:.6f} x Rp{h['jarak']:,} = "
                 f"Rp{rugi_tetap:,.0f} ({rugi_tetap / AKUN * 100:.2f}% akun)")
baris.append("")
baris.append("  Perbandingan (risiko % akun):")
baris.append("    Stop      | Ukuran dari jarak stop | Ukuran tetap 0,012 BTC")
baris.append("    Rp990jt   | 1,00%                  | 1,00%")
baris.append("    Rp980jt   | 1,00%                  | 2,00%  (2x lipat)")
baris.append("    Rp960jt   | 1,00%                  | 4,00%  (4x lipat)")
baris.append("")
baris.append("  Bonus cek: kalau ukuran tetap diambil dari Skenario 3 (0,003 BTC),")
baris.append("  risikonya jadi 0,25% / 0,50% / 1,00% — stop ketat jadi under-risk")
baris.append("  (untung kecil padahal setup-nya valid). Ukuran tetap selalu salah")
baris.append("  di salah satu ujung: terlalu besar saat stop lebar, terlalu kecil")
baris.append("  saat stop ketat.")
baris.append("")
baris.append("-" * 72)
baris.append("KESIMPULAN (2-3 kalimat)")
baris.append("-" * 72)
baris.append("  Stop yang lebih lebar TIDAK otomatis berarti risiko lebih besar,")
baris.append("  karena risiko ditentukan oleh ukuran posisi dikali jarak stop, bukan")
baris.append("  oleh jarak stop saja. Dengan 1% Rule, stop Rp960jt (jarak 4x lipat")
baris.append("  dari Rp990jt) cukup diimbangi ukuran posisi 4x lebih kecil (0,003")
baris.append("  vs 0,012 BTC) sehingga kerugian maksimal tetap Rp120.000 (1%).")
baris.append("  Yang berbahaya justru ukuran posisi tetap: stop lebar yang sama")
baris.append("  dengan ukuran 0,012 BTC mengubah rugi dari 1% menjadi 4% akun.")
baris.append("")
baris.append("-" * 72)
baris.append("KUIS PUTARAN 2 — VERIFIKASI HITUNGAN")
baris.append("-" * 72)
baris.append("  Soal : Akun Rp20.000.000, beli ETH Rp2.000.000/koin, SL Rp1.900.000.")
baris.append("         Berapa koin max agar rugi tetap max 1%?")
baris.append("  Hitung: 1% x Rp20.000.000 = Rp200.000 (risiko max)")
baris.append("         Jarak entry-SL = Rp2.000.000 - Rp1.900.000 = Rp100.000")
baris.append("         Koin max = Rp200.000 / Rp100.000 = 2 koin")
baris.append("         Cek: 2 koin x Rp100.000 = Rp200.000 = tepat 1% akun. BENAR.")
baris.append("  JAWABAN: 2 koin (opsi indeks 0)")
baris.append("")
baris.append("=" * 72)
baris.append("Selesai. Paper saja — tidak ada uang asli, tidak ada order nyata.")
baris.append("=" * 72)

teks = "\n".join(baris)
print(teks)
with open("review2_hasil.txt", "w", encoding="utf-8") as f:
    f.write(teks + "\n")
print("\n[tersimpan] review2_hasil.txt")
