#!/usr/bin/env python3
"""
Trading Kripto — L1 Anatomi Candle — PUTARAN 2 (reviewId 5)
Latihan: 12 candle terakhir ETH/USDT H4 (bukan BTC/USDT D1 seperti putaran 1),
tabel lengkap + 2 candle paling decisif + 2 candle paling ragu + banding H4 vs D1.
PAPER/CHART DEMO SAJA — tidak ada uang asli, tidak ada trade.
Sumber data: Binance public REST API (mirror resmi data pasar),
https://data-api.binance.vision/api/v3/klines (api.binance.com mengembalikan
HTTP 451 dari VM ini). Data diambil live saat skrip dijalankan.
Dijalankan: 2026-11-20 ~19:47 WIB (12:47 UTC).
"""
import json
import urllib.request
import datetime

API = "https://data-api.binance.vision/api/v3/klines"


def fetch(symbol, interval, limit):
    url = f"{API}?symbol={symbol}&interval={interval}&limit={limit}"
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def ts(ms):
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def analyze(k):
    o, h, l, c = (float(x) for x in k[1:5])
    body = abs(c - o)
    rng = h - l
    uw = h - max(o, c)
    lw = min(o, c) - l
    return dict(o=o, h=h, l=l, c=c, body=body, uw=uw, lw=lw, rng=rng,
                body_pct=100 * body / rng, wick_pct=100 * (uw + lw) / rng,
                wick_body=(uw + lw) / body if body > 0 else float("inf"),
                arah="bullish" if c >= o else "bearish")


def main():
    h4 = fetch("ETHUSDT", "4h", 12)
    d1 = fetch("ETHUSDT", "1d", 10)
    print("=" * 100)
    print("L1 — ANATOMI CANDLE — PUTARAN 2 (reviewId 5) — ETH/USDT H4")
    print("Sumber data: Binance public REST API, data-api.binance.vision/api/v3/klines")
    print(f"Diambil: {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC")
    print("Mode: demo/chart saja, PAPER TRADING — tanpa uang asli.")
    print("=" * 100)
    print()
    print("TABEL 12 CANDLE TERAKHIR ETH/USDT H4")
    print("-" * 100)
    print(f"{'Waktu (UTC)':<20}{'Open':>9}{'High':>9}{'Low':>9}{'Close':>9}"
          f"{'Body':>8}{'UpWick':>8}{'LoWick':>8}{'Range':>8}{'Body%':>7}")
    print("-" * 100)
    rows = []
    for k in h4:
        a = analyze(k)
        rows.append((ts(int(k[0])), a))
        print(f"{ts(int(k[0])):<20}{a['o']:>9.2f}{a['h']:>9.2f}{a['l']:>9.2f}{a['c']:>9.2f}"
              f"{a['body']:>8.2f}{a['uw']:>8.2f}{a['lw']:>8.2f}{a['rng']:>8.2f}{a['body_pct']:>6.1f}%")
    print("-" * 100)
    last_close_ms = int(h4[-1][6])
    now_ms = int(datetime.datetime.now(datetime.timezone.utc).timestamp() * 1000)
    if last_close_ms > now_ms:
        print("CATATAN: candle H4 terakhir (12:00 UTC 20 Nov) BELUM TUTUP saat data diambil")
        print("(tutup 16:00 UTC) — angkanya masih bisa berubah; 11 candle sebelumnya sudah tutup.")
    print()

    decisif = sorted(rows, key=lambda r: -r[1]["body_pct"])[:2]
    ragu = sorted(rows, key=lambda r: -r[1]["wick_body"])[:2]
    print("1) DUA CANDLE PALING DECISIF (rasio body/range tertinggi)")
    print("-" * 100)
    for t, a in decisif:
        print(f"  * {t} — {a['arah']}, body {a['body']:.2f} dari range {a['rng']:.2f} "
              f"= {a['body_pct']:.1f}% (upper wick {a['uw']:.2f}, lower wick {a['lw']:.2f})")
    print()
    print("2) DUA CANDLE PALING RAGU / PALING BANYAK PENOLAKAN (total wick vs body)")
    print("-" * 100)
    for t, a in ragu:
        print(f"  * {t} — {a['arah']}, total wick {a['uw'] + a['lw']:.2f} vs body {a['body']:.2f} "
              f"= {a['wick_body']:.2f}x body (body/range hanya {a['body_pct']:.1f}%)")
    print()
    print("INTERPRETASI KEEMPAT CANDLE (1-2 kalimat tiap candle)")
    print("-" * 100)
    print("  a) 2026-11-18 20:00 UTC (decisif, bullish, body 59,7%):")
    print("     Pembeli mendorong harga dari open 1756,01 ke close 1777,19 dan close dekat high")
    print("     (upper wick hanya 6,81) — penolakan dari penjual di atas hampir tidak ada.")
    print("     Konfirmasi: candle H4 berikutnya harus close di atas 1777,19 agar dorongan ini")
    print("     dianggap berlanjut, bukan sekadar pantulan satu candle.")
    print()
    print("  b) 2026-11-19 04:00 UTC (decisif, bullish, body 59,2%):")
    print("     Open = low (1793,88, lower wick 0,00): pembeli menguasai penuh sejak candle dibuka")
    print("     sampai close 1804,28; penolakan atas kecil (high 1811,44, upper wick 7,16).")
    print("     Konfirmasi: close H4 berikutnya di atas 1804,28 (atau bertahan di atas 1800)")
    print("     sebelum menganggap level 1800-an sudah diterima pasar.")
    print()
    print("  c) 2026-11-20 04:00 UTC (paling ragu, lower wick 28,36 = 4,3x body):")
    print("     Penjual sempat menekan harga jauh ke 1717,82, tetapi pembeli menolak keras dan")
    print("     menutup candle di 1752,78 — pantulan dari bawah, bukan kekuatan beli dari open.")
    print("     Konfirmasi: candle berikutnya harus close di atas 1752,78 dengan body besar;")
    print("     kalau malah close di bawah 1717,82, penolakan itu gagal dan tekanan jual lanjut.")
    print()
    print("  d) 2026-11-20 08:00 UTC (ragu, upper wick 10,56 = 2,8x body):")
    print("     Pembeli sempat mendorong ke 1763,33, tetapi penjual menekan balik dan harga ditutup")
    print("     1749,02 — sedikit di bawah open 1752,77 — jadi dorongan beli di sesi ini ditolak.")
    print("     Konfirmasi: close berikutnya di bawah low 1743,10 menegaskan penolakan atas;")
    print("     close di atas 1763,33 sebaliknya membatalkan penolakan itu.")
    print()
    print("3) BANDINGKAN SATU CANDLE H4 DENGAN CANDLE D1 PADA HARI YANG SAMA")
    print("-" * 100)
    h4_19 = [a for t, a in rows if t.startswith("2026-11-19 12:00")][0]
    d1_19 = None
    for k in d1:
        if datetime.datetime.fromtimestamp(int(k[0]) / 1000, datetime.timezone.utc).strftime("%Y-%m-%d") == "2026-11-19":
            d1_19 = analyze(k)
    print(f"  H4 2026-11-19 12:00 UTC: O {h4_19['o']:.2f} H {h4_19['h']:.2f} L {h4_19['l']:.2f} "
          f"C {h4_19['c']:.2f} — body {h4_19['body']:.2f} ({h4_19['body_pct']:.1f}% dari range), "
          f"bearish, upper wick {h4_19['uw']:.2f}, lower wick {h4_19['lw']:.2f}.")
    print(f"  D1 2026-11-19: O {d1_19['o']:.2f} H {d1_19['h']:.2f} L {d1_19['l']:.2f} "
          f"C {d1_19['c']:.2f} — body {d1_19['body']:.2f} ({d1_19['body_pct']:.1f}% dari range), "
          f"bearish, upper wick {d1_19['uw']:.2f}, lower wick {d1_19['lw']:.2f}.")
    print()
    print("  KESIMPULAN (2 kalimat): Ceritanya BERBEDA. Candle H4 pukul 12:00 tanggal 19 Nov")
    print("  menunjukkan penjualan yang decisif (body 51,6% dari range, close jauh di bawah open),")
    print("  sedangkan candle D1 hari yang sama tampak ragu (body hanya 24,4% dengan upper wick")
    print("  panjang 40,38) karena pagi hari harga sempat naik kuat ke 1817,57 sebelum ditekan")
    print("  turun ke 1736,28 — jadi D1 merangkum tarik-menarik seharian, H4 memperlihatkan")
    print("  sesi mana penjual benar-benar menang.")
    print()
    print("KUIS PUTARAN 2 — VERIFIKASI HITUNGAN")
    print("-" * 100)
    print("  Soal: candle ETH H4: Open $3.500, High $3.580, Low $3.420, Close $3.450.")
    print("  Body kecil, upper wick paling panjang, lower wick pendek. Interpretasi?")
    o, h, l, c = 3500, 3580, 3420, 3450
    body, uw, lw = abs(c - o), h - max(o, c), min(o, c) - l
    print(f"  Hitungan: body |3450-3500| = {body}; upper wick 3580-3500 = {uw}; "
          f"lower wick 3450-3420 = {lw}. Upper wick ({uw}) > body ({body}) > lower wick ({lw}).")
    print("  Jawaban benar: indeks 1 — \"Penjual menolak harga tinggi — harga sempat naik jauh")
    print("  di atas open, lalu ditekan turun dan ditutup sedikit di bawah open.\"")
    print()
    print("PENUTUP: semua di atas hanya analisis kertas/chart. Tidak ada posisi dibuka,")
    print("tidak ada uang asli yang dipakai.")


if __name__ == "__main__":
    main()
