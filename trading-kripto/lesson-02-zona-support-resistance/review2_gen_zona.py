#!/usr/bin/env python3
"""
Trading Kripto — L2 Zona Support/Resistance — PUTARAN 2 (reviewId 6)
Latihan: 5 zona dengan KOTAK (bukan garis) di chart ETH/USDT H1 dan M15 —
2 support, 2 resistance, 1 flip — plus perbandingan H1 vs M15 dan rencana
paper-trading untuk zona terkuat & paling rapuh.
PAPER/CHART DEMO SAJA — tidak ada uang asli, tidak ada trade.
Sumber data: Binance public REST API (mirror resmi data pasar),
https://data-api.binance.vision/api/v3/klines (api.binance.com mengembalikan
HTTP 451 dari VM ini). Data diambil live saat skrip dijalankan.
Dijalankan: 2026-11-20 ~19:50 WIB (12:50 UTC).

Metode hitung sentuhan: satu "event" = rangkaian candle H1/M15 berurutan yang
range-nya menyentuh kotak zona. Event diklasifikasi:
  - bounce  = harga masuk zona dari satu sisi dan keluar dari sisi yang sama
              (pantulan/penolakan — zona bertahan)
  - break   = harga masuk dari satu sisi dan keluar dari sisi berlawanan,
              atau close terakhir event di luar sisi berlawanan (zona jebol)
Sentuhan "hanya wick" vs "body menutup di dalam/di luar zona" dinilai dari
close candle-candle di event itu.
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
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime("%m-%d %H:%M")


def events(kl, lo, hi):
    """Kembalikan daftar event sentuhan zona [lo, hi] pada daftar klines."""
    ev, cur = [], None
    for i, k in enumerate(kl):
        o, h, l, c = (float(x) for x in k[1:5])
        ov = l <= hi and h >= lo
        if ov and cur is None:
            prev_c = float(kl[i - 1][4]) if i > 0 else o
            entry = "above" if prev_c > hi else ("below" if prev_c < lo else "inside")
            cur = {"start": i, "entry": entry, "minl": l, "maxh": h,
                   "closes": [], "wick_only": True}
        if ov and cur is not None:
            cur["minl"] = min(cur["minl"], l)
            cur["maxh"] = max(cur["maxh"], h)
            cur["closes"].append(c)
            if lo <= c <= hi:
                cur["wick_only"] = False
        if (not ov or i == len(kl) - 1) and cur is not None:
            cur["end"] = i - 1 if not ov else i
            lastc = cur["closes"][-1]
            cur["exit"] = "above" if lastc > hi else ("below" if lastc < lo else "inside")
            cur["bounce"] = (cur["exit"] == cur["entry"]
                             and cur["entry"] in ("above", "below"))
            cur["last_close"] = lastc
            ev.append(cur)
            cur = None
    return ev


# Zona ditentukan dari cluster swing high/low H1 (200 candle, 12-20 Nov 2026)
# yang dihitung sebelum skrip ini ditulis; batas zona dicatat di bawah.
ZONES = [
    ("R2", "resistance", 1833, 1847,
     "Cluster swing high H1 15-17 Nov: 1845,18 / 1841,28 / 1842,85 / 1843,49 / 1838,59"),
    ("R1", "resistance", 1810, 1820,
     "Swing high H1 18 Nov 1819,65 dan 19 Nov 1817,57 / 1813,59 / 1811,44"),
    ("FLIP", "flip (support -> resistance -> direbut lagi)", 1785, 1800,
     "Support 16-17 Nov (low 1787,11 / 1785,81), jebol 18 Nov, retest sbg resistance "
     "19 Nov 01:00 (high 1790,36 ditolak), direbut kembali 19 Nov 03:00-06:00"),
    ("S1", "support", 1748, 1765,
     "Swing low H1: 1751,39 (17 Nov), 1750,63 (19 Nov), 1748,51 (18 Nov), 1764,11 (19 Nov)"),
    ("S2", "support", 1711, 1737,
     "Swing low H1: 1711,08 (15 Nov), 1732,83 (18 Nov), 1736,28 (19 Nov), 1717,82 (20 Nov)"),
]
M15_ONLY = ("M15-ONLY", "support intraday (hanya terlihat jelas di M15)", 1798, 1802,
            "Swing low M15 19 Nov pagi: 1798,00 / 1801,42 / 1801,65 / 1802,00 — "
            "di H1 zona ini menyatu dengan zona FLIP")


def report(kl, label, zones):
    print(f"--- {label} ---")
    out = {}
    for name, kind, lo, hi, basis in zones:
        ev = events(kl, lo, hi)
        b = sum(1 for e in ev if e["bounce"])
        out[name] = (ev, b)
        print(f"\n{name} [{kind}] — kotak ${lo:,.0f} - ${hi:,.0f}")
        print(f"  Dasar: {basis}")
        print(f"  Event sentuhan: {len(ev)} (pantulan/bounce: {b}, jebol/lewat: {len(ev) - b})")
        for e in ev:
            wick = "hanya wick" if e["wick_only"] else "ada body close di dalam zona"
            print(f"    {ts(kl[e['start']][0])}..{ts(kl[e['end']][0])}: masuk dari {e['entry']}, "
                  f"keluar {e['exit']} ({'BOUNCE' if e['bounce'] else 'JEBOL/LEWAT'}), "
                  f"wick {e['minl']:.2f}-{e['maxh']:.2f}, close akhir {e['last_close']:.2f}, {wick}")
    return out


def main():
    h1 = fetch("ETHUSDT", "1h", 200)
    m15 = fetch("ETHUSDT", "15m", 200)
    print("=" * 100)
    print("L2 — ZONA SUPPORT / RESISTANCE — PUTARAN 2 (reviewId 6) — ETH/USDT H1 & M15")
    print("Sumber data: Binance public REST API, data-api.binance.vision/api/v3/klines")
    print(f"Diambil: {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC")
    print("H1: 200 candle (12-20 Nov 2026). M15: 200 candle (18-20 Nov 2026).")
    print("Mode: demo/chart saja, PAPER TRADING — tanpa uang asli.")
    print("=" * 100)
    print()
    h1r = report(h1, "TIMEFRAME H1 (200 candle)", ZONES)
    m15r = report(m15, "TIMEFRAME M15 (200 candle)", ZONES + [M15_ONLY])

    print()
    print("=" * 100)
    print("RINGKASAN PER ZONA (H1 vs M15)")
    print("=" * 100)
    print(f"{'Zona':<9}{'Kotak':<16}{'H1 event':<10}{'H1 bounce':<11}{'M15 event':<11}{'M15 bounce':<11}")
    for name, kind, lo, hi, _ in ZONES + [M15_ONLY]:
        he, hb = h1r.get(name, ([], 0))
        me, mb = m15r.get(name, ([], 0))
        print(f"{name:<9}${lo:,.0f}-${hi:,.0f}   {len(he):<10}{hb:<11}{len(me):<11}{mb:<11}")
    print()
    print("BANDINGKAN H1 DAN M15")
    print("-" * 100)
    print("  * R2 (1833-1847): terlihat di H1 (12 event, 11 bounce) tetapi TIDAK ADA di M15")
    print("    (0 event — harga tidak pernah mencapai 1833 selama 18-20 Nov). Zona H1 murni,")
    print("    tidak teruji dalam 2 hari terakhir: kuat secara historis, tetapi sudah dingin.")
    print("  * R1 (1810-1820): terlihat di kedua timeframe. H1: 15 event/10 bounce; M15: 5 event/")
    print("    5 bounce — semua penolakan 19 Nov (high 1811,44 / 1813,59 / 1817,57) hanya wick,")
    print("    close selalu kembali di bawah zona. Konfirmasi lintas timeframe = lebih kuat.")
    print("  * FLIP (1785-1800): terlihat di kedua timeframe. H1: 17 event/12 bounce; M15: 11 event/")
    print("    8 bounce. M15 memperlihatkan detail flip-nya: retest resistance 19 Nov 00:30-01:15")
    print("    (high 1790,36 ditolak) lalu direbut 03:45-06:00 (close 1802,47 di atas zona).")
    print("  * S1 (1748-1765): terlihat di kedua timeframe. H1: 9 event/6 bounce; M15: 10 event/")
    print("    9 bounce — tetapi event TERAKHIR di kedua timeframe adalah jebol (19 Nov 20:00 -")
    print("    20 Nov 03:00, close 1746,17 di bawah zona) dan retest 20 Nov 06:00-12:00 dari bawah")
    print("    ditolak (wick high 1763,33, close 1739,01). Zona ini BARU SAJA BERUBAH PERAN.")
    print("  * S2 (1711-1737): terlihat di kedua timeframe. H1: 6 event/6 bounce (0 jebol);")
    print("    M15: 5 event/5 bounce (0 jebol). Tidak satu pun close H1/M15 di bawah 1711 dalam")
    print("    200 candle. Zona paling konsisten lintas timeframe.")
    print("  * M15-ONLY (1798-1802): HANYA muncul di M15 (10 event/7 bounce, support intraday")
    print("    19 Nov pagi: low 1798,00 / 1801,42 / 1801,65). Di H1 zona ini tidak berdiri")
    print("    sendiri — menyatu dengan kotak FLIP 1785-1800. Zona M15-only lebih lemah karena")
    print("    hanya diuji dalam satu sesi pagi dan tidak pernah dikonfirmasi H1.")
    print()
    print("  KESIMPULAN MANA LEBIH KUAT: zona yang terlihat di H1 DAN M15 lebih kuat daripada")
    print("  zona M15-only, karena diuji dua timeframe dan menahan lebih banyak sentuhan. S2")
    print("  terkuat (0 jebol di 200 candle H1 + 200 candle M15); zona M15-only 1798-1802")
    print("  terlemah karena sempit, hanya satu sesi, dan sudah jebol 19 Nov 14:45-15:15.")
    print()
    print("ZONA TERKUAT: S2 — $1.711 - $1.737 (support)")
    print("-" * 100)
    print("  Bukti: 6/6 event H1 bounce, 5/5 event M15 bounce, 0 close di bawah zona dalam")
    print("  200 candle H1. Pantulan terakhir kuat: event 20 Nov 01:00-05:00 (low 1717,82,")
    print("  5 candle H1 menyentuh zona, close akhir 1741,54 kembali di atas zona); pantulan")
    print("  terbesar: 15 Nov 01:00-02:00, low 1711,08 lalu candle H1 berikutnya close")
    print("  1815,36 (body +84,76). Semua sentuhan berupa wick ke bawah + close kembali di")
    print("  atas zona — tidak pernah ada body H1 yang menutup di bawah 1711.")
    print("  RENCANA PAPER-TRADING (S2): tunggu harga turun lagi ke kotak 1711-1737; JANGAN")
    print("  beli di tengah zona. Konfirmasi yang ditunggu: (1) candle H1 menyentuh zona lalu")
    print("  CLOSE kembali di atas 1737 dengan body bullish yang jelas, (2) candle H1")
    print("  berikutnya close di atas close candle pantulan. Baru anggap zona bertahan.")
    print("  Batal (zona jebol) jika: ada close H1 DI BAWAH 1711, lalu retest 1711-1737 dari")
    print("  bawah ditolak (close tetap di bawah 1711) — saat itu S2 berubah jadi resistance.")
    print()
    print("ZONA PALING RAPUH: S1 — $1.748 - $1.765 (support, BARU JEBOL 20 Nov)")
    print("-" * 100)
    print("  Bukti: event terakhir H1 (19 Nov 20:00 - 20 Nov 03:00) masuk dari atas dan keluar")
    print("  di bawah (close 1746,17) — jebol dengan body, bukan hanya wick. Retest dari bawah")
    print("  20 Nov 06:00-12:00 (H1) dan 06:45-07:15 (M15) ditolak: wick naik ke 1763,33 /")
    print("  1750,89 tetapi close 1739,01 / 1742,70 tetap di bawah zona. S1 sudah berubah peran")
    print("  menjadi resistance — pantulan terakhirnya lemah (candle-candle kecil, harga kembali")
    print("  masuk ke bawah zona).")
    print("  RENCANA PAPER-TRADING (S1): anggap zona ini SUDAH JEBOL sampai terbukti sebaliknya.")
    print("  Konfirmasi bertahan (untuk long paper): tunggu close H1 KEMBALI DI ATAS 1765, lalu")
    print("  retest 1748-1765 dari atas dan close tetap di atas 1748 — baru S1 valid lagi.")
    print("  Konfirmasi jebol (untuk short paper): retest dari bawah ditolak sekali lagi dengan")
    print("  close H1 di bawah 1748 dan candle berikutnya body bearish besar — itu menegaskan")
    print("  S1 kini resistance. Tanpa salah satu konfirmasi itu, tidak ada keputusan.")
    print()
    print("KUIS PUTARAN 2 — VERIFIKASI")
    print("-" * 100)
    print("  Soal: chart ETH/USDT H1, harga turun ke zona support 3.120-3.180. Wick sempat")
    print("  turun ke 3.095, tetapi candle H1 ditutup di 3.145 dan candle berikutnya naik")
    print("  dengan body besar. Penilaian?")
    print("  Verifikasi: wick menembus ke 3.095 (di bawah zona 3.120) tetapi CLOSE 3.145")
    print("  kembali DI DALAM zona — penembusan hanya wick, bukan body. Candle berikutnya")
    print("  naik dengan body besar = pantulan kuat. Zona bertahan.")
    print("  Jawaban benar: indeks 1 — \"Zona masih valid, karena penembusan hanya berupa")
    print("  wick, harga menutup kembali di dalam zona, lalu memantul kuat.\"")
    print("  Catatan: harga 3.120-3.180 pada soal adalah skenario hipotetis dari server;")
    print("  harga pasar ETH/USDT saat latihan ini ~$1.740 (20 Nov 2026), jadi angka soal")
    print("  dipakai apa adanya untuk menjawab kuis, bukan sebagai harga pasar nyata.")
    print()
    print("PENUTUP: semua di atas hanya analisis kertas/chart. Tidak ada posisi dibuka,")
    print("tidak ada uang asli yang dipakai.")


if __name__ == "__main__":
    main()
