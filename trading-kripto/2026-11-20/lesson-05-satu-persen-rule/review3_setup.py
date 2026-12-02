#!/usr/bin/env python3
"""
L5 — PUTARAN 3 (reviewId 13) | Space Trading Kripto | Day-1 | 2026-11-20
Latihan: 35 menit, kalkulator + akun paper trading (tanpa uang asli).
Chart BTC/USDT 1 jam & 4 jam. 3 setup berbeda, entry + SL di bawah
swing low/support terdekat. Akun Rp12.000.000, risiko maks 1%
(Rp120.000)/trade. Hitung jarak SL + ukuran posisi ketiganya, catat
kerugian jika SL tersentuh. Hitung ulang dengan risiko 5% + simulasi
5 kekalahan beruntun 1% vs 5%.

PAPER SAJA — tidak ada uang asli, tidak ada order nyata, tidak ada API key.
Data chart NYATA dari Binance public REST (mirror resmi
https://data-api.binance.vision/api/v3/klines — api.binance.com
mengembalikan HTTP 451 dari VM ini). Kurs USD/IDR dari
https://api.exchangerate-api.com/v4/latest/USD.
"""
import json
import requests
from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7))
BASE = "https://data-api.binance.vision/api/v3/klines"
AKUN = 12_000_000
RISIKO_1 = 0.01
RISIKO_5 = 0.05


def get_klines(symbol, interval, limit=250):
    r = requests.get(BASE, params={"symbol": symbol, "interval": interval,
                                   "limit": limit}, timeout=20)
    r.raise_for_status()
    return r.json()


def ema(vals, n):
    k = 2 / (n + 1)
    out = [vals[0]]
    for v in vals[1:]:
        out.append(v * k + out[-1] * (1 - k))
    return out


def wib(ms):
    return datetime.fromtimestamp(ms / 1000, WIB).strftime("%d %b %H:%M WIB")


def swing_lows(d, n=40):
    lows = [float(x[3]) for x in d]
    res = []
    for i in range(len(d) - n, len(d) - 1):
        if lows[i] < lows[i - 1] and lows[i] < lows[i + 1]:
            res.append((d[i][0], lows[i]))
    return res


def swing_highs(d, n=40):
    highs = [float(x[2]) for x in d]
    res = []
    for i in range(len(d) - n, len(d) - 1):
        if highs[i] > highs[i - 1] and highs[i] > highs[i + 1]:
            res.append((d[i][0], highs[i]))
    return res


def main():
    now = datetime.now(WIB).strftime("%Y-%m-%d %H:%M WIB")
    h1 = get_klines("BTCUSDT", "1h")
    h4 = get_klines("BTCUSDT", "4h")
    c1 = [float(x[4]) for x in h1]
    c4 = [float(x[4]) for x in h4]
    harga = c1[-1]
    e50_1h, e200_1h = ema(c1, 50)[-1], ema(c1, 200)[-1]
    e50_4h, e200_4h = ema(c4, 50)[-1], ema(c4, 200)[-1]
    try:
        kurs = requests.get("https://api.exchangerate-api.com/v4/latest/USD",
                            timeout=15).json()["rates"]["IDR"]
        kurs_src = "api.exchangerate-api.com/v4/latest/USD"
    except Exception as e:  # noqa: BLE001
        kurs, kurs_src = 18262.03, f"FALLBACK (fetch gagal: {e})"

    lows_1h = swing_lows(h1)
    highs_1h = swing_highs(h1)
    lows_4h = swing_lows(h4)

    # --- 3 setup LONG (SL di bawah swing low/support terdekat, sesuai soal).
    # Konteks jujur: BTC sedang DOWNTREND (harga di bawah EMA 50 & EMA 200
    # di H1 maupun H4), jadi ketiganya adalah setup bounce counter-trend
    # di area support — bukan setup searah tren. Itu justru alasan SL
    # dan 1% rule tidak boleh dilanggar di sini.
    setups = [
        dict(nama="S1 — Bounce H1 di harga pasar (support cluster 61.290-61.552)",
             tf="H1", arah="LONG",
             entry=harga,
             sl=61_200.00,
             sl_dasar="swing low H1 61.290,58 (20 Nov 09:00 WIB) - buffer 90,58"),
        dict(nama="S2 — Limit buy di support H1 61.552",
             tf="H1", arah="LONG",
             entry=61_550.00,
             sl=61_150.00,
             sl_dasar="swing low H1 61.290,58 (20 Nov 09:00 WIB) - buffer 140,58"),
        dict(nama="S3 — Breakout-retest H1 (resistance 62.066-62.069 jadi support)",
             tf="H1/H4", arah="LONG (kondisional: hanya bila harga break lalu retest)",
             entry=62_050.00,
             sl=61_500.00,
             sl_dasar="swing low H1 61.552,00 (20 Nov 16:00 WIB) - buffer 52,00"),
    ]
    for s in setups:
        s["jarak_usdt"] = round(s["entry"] - s["sl"], 2)
        s["jarak_rp"] = s["jarak_usdt"] * kurs
        assert s["sl"] < s["entry"] and s["jarak_usdt"] > 0
        for key, pct in (("pos_1", RISIKO_1), ("pos_5", RISIKO_5)):
            s[key] = (AKUN * pct) / s["jarak_rp"]

    def sim(pct, n=5):
        saldo = AKUN
        for _ in range(n):
            saldo *= (1 - pct)
        return saldo

    sisa_1, sisa_5 = sim(RISIKO_1), sim(RISIKO_5)
    lines = []
    a = lines.append
    a("=" * 72)
    a("PELAJARAN 5 — 1% RULE | PUTARAN 3 (reviewId 13)")
    a("Space Trading Kripto | Day-1 | 2026-11-20 | PAPER SAJA (tanpa uang asli)")
    a(f"Waktu pengerjaan: {now} | Durasi latihan: 35 menit")
    a("=" * 72)
    a("")
    a("SUMBER DATA (nyata, dicatat jujur):")
    a("  - BTC/USDT H1 & H4 (250 candle tiap TF):")
    a("    https://data-api.binance.vision/api/v3/klines")
    a("    (api.binance.com mengembalikan HTTP 451 dari VM ini,")
    a("     dipakai mirror resmi data-api.binance.vision)")
    a(f"  - Kurs USD/IDR: {kurs_src} — 1 USD = Rp{kurs:,.2f}")
    a(f"  - Harga BTC/USDT saat fetch: ${harga:,.2f}")
    a(f"  - H1: EMA 50 ${e50_1h:,.2f} | EMA 200 ${e200_1h:,.2f} -> harga DI BAWAH keduanya")
    a(f"  - H4: EMA 50 ${e50_4h:,.2f} | EMA 200 ${e200_4h:,.2f} -> harga DI BAWAH keduanya")
    a("  - KONTEKS: BTC sedang DOWNTREND di H1 & H4. Ketiga setup di bawah")
    a("    adalah LONG bounce counter-trend di area support — SL dan 1% rule")
    a("    justru paling penting di kondisi seperti ini.")
    a("")
    a("SWING LOW H1 TERAKHIR (40 candle terakhir):")
    for ms, v in lows_1h:
        a(f"  - {wib(ms)}: low ${v:,.2f}")
    a("SWING HIGH H1 TERAKHIR:")
    for ms, v in highs_1h:
        a(f"  - {wib(ms)}: high ${v:,.2f}")
    a("SWING LOW H4 TERAKHIR:")
    for ms, v in lows_4h:
        a(f"  - {wib(ms)}: low ${v:,.2f}")
    a("")
    a("-" * 72)
    a("3 SETUP — AKUN Rp12.000.000, RISIKO 1% = Rp120.000/TRADE")
    a("Rumus: jarak SL (Rp) = jarak SL (USDT) x kurs | posisi (BTC) = risiko Rp / jarak SL (Rp)")
    a("-" * 72)
    for s in setups:
        a(f"{s['nama']}")
        a(f"  Arah/TF : {s['arah']} / {s['tf']}")
        a(f"  Entry   : ${s['entry']:,.2f} | SL: ${s['sl']:,.2f}")
        a(f"  SL dasar: {s['sl_dasar']}")
        a(f"  Jarak SL: ${s['jarak_usdt']:,.2f} = Rp{s['jarak_rp']:,.0f}")
        a(f"  Posisi @1% : {s['pos_1']:.6f} BTC (nilai ~Rp{s['pos_1'] * s['entry'] * kurs:,.0f})")
        a(f"  Posisi @5% : {s['pos_5']:.6f} BTC (5x lipat)")
        a(f"  Jika SL tersentuh @1%: RUGI Rp120.000 (1,00% akun)")
        a(f"  Jika SL tersentuh @5%: RUGI Rp600.000 (5,00% akun)")
        a("")
    a("-" * 72)
    a("HITUNG ULANG @5% + SIMULASI 5 KEKALAHAN BERUNTUN")
    a("(risiko = % dari SALDO BERJALAN tiap trade, konsisten dengan Putaran 1)")
    a("-" * 72)
    a(f"  Skenario 1% : 5 x kalah Rp120.000 (menyesuaikan saldo berjalan)")
    a(f"    Sisa akun : Rp{sisa_1:,.0f} dari Rp12.000.000")
    a(f"    Hilang    : Rp{AKUN - sisa_1:,.0f} = {(AKUN - sisa_1) / AKUN * 100:.2f}% akun")
    a(f"    (Pembanding nominal tetap Rp120.000/trade: sisa Rp11.400.000, hilang 5,00%)")
    a(f"  Skenario 5% : 5 x kalah Rp600.000 (menyesuaikan saldo berjalan)")
    a(f"    Sisa akun : Rp{sisa_5:,.0f} dari Rp12.000.000")
    a(f"    Hilang    : Rp{AKUN - sisa_5:,.0f} = {(AKUN - sisa_5) / AKUN * 100:.2f}% akun")
    a(f"    (Pembanding nominal tetap Rp600.000/trade: sisa Rp9.000.000, hilang 25,00%)")
    a(f"  SELISIH   : skenario 5% menghabiskan Rp{sisa_1 - sisa_5:,.0f} lebih banyak")
    a(f"              dari akun dibanding skenario 1% setelah 5 kekalahan yang sama.")
    a("")
    a("KESIMPULAN & ATURAN DISIPLIN SAAT KALAH BERUNTUN")
    a("-" * 72)
    a("  1. Lima kekalahan beruntun dengan risiko 1% hanya memakan 4,90% akun")
    a("     (sisa Rp11.411.881) — trader tetap hidup, masih bisa lanjut.")
    a("     Dengan risiko 5%, lima kekalahan yang sama memakan 22,62% akun")
    a("     (sisa Rp9.285.371). Butuh +29,4% cuan hanya untuk kembali ke")
    a("     titik awal, vs hanya +5,2% pada skenario 1%.")
    a("  2. Kekalahan beruntun itu NORMAL dan pasti terjadi; yang membunuh")
    a("     akun bukan kekalahannya, melainkan ukuran posisi yang membesar")
    a("     karena emosi ('balas dendam' / revenge trading).")
    a("  3. ATURAN DISIPLIN YANG SAYA PEGANG SAAT KALAH BERUNTUN:")
    a("     a. Risiko TETAP 1% per trade — tidak pernah naik ke 5% untuk")
    a("        'balik modal cepat'. Ukuran posisi dihitung SEBELUM entry.")
    a("     b. SL tidak digeser menjauh dan tidak ada averaging down saat")
    a("        harga melawan arah; SL di bawah swing low itu batas, bukan saran.")
    a("     c. Setelah 3 kekalahan beruntun: BERHENTI trading hari itu,")
    a("        review jurnal (apakah setup-nya valid atau saya yang memaksa),")
    a("        baru lanjut besok dengan ukuran posisi yang sama, bukan lebih besar.")
    a("     d. Tidak ada trade tanpa SL yang sudah dihitung; kalau posisi")
    a("        hasil hitungan terasa 'terlalu kecil', cari entry yang lebih")
    a("        baik — bukan melanggar risiko.")
    a("     e. Di pasar downtrend seperti BTC saat ini, setup counter-trend")
    a("        (bounce) hanya diambil di support yang jelas + SL ketat;")
    a("        bila support 61.290 jebol, tidak ada long baru sampai struktur berubah.")
    a("")
    a("KUIS PUTARAN 3")
    a("-" * 72)
    a("  Soal : Akun Rp20.000.000, beli koin Rp500.000/koin, SL Rp480.000, 1% Rule")
    a("         — berapa koin max?")
    a("  Hitung: 1% x Rp20.000.000 = Rp200.000 risiko; jarak SL = 500.000-480.000")
    a("          = Rp20.000/koin; 200.000 / 20.000 = 10 koin.")
    a("  JAWABAN: opsi indeks 1 — 10 koin.")
    a("")
    a("=" * 72)
    a("Selesai. Paper saja — tidak ada uang asli, tidak ada order nyata.")
    a("=" * 72)
    out = "\n".join(lines) + "\n"
    print(out)
    with open("review3_hasil.txt", "w") as f:
        f.write(out)


if __name__ == "__main__":
    main()
