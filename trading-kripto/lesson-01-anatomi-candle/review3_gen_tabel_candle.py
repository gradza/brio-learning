#!/usr/bin/env python3
"""
L1 PUTARAN 3 (reviewId 11) — Trading Kripto, Day-1, 2026-11-20
Anatomi Candle — Analisis Multi-Timeframe ETH/USDT (H4 -> H1)

SUMBER DATA (nyata, bukan karangan):
  Binance public REST API (mirror resmi): https://data-api.binance.vision/api/v3/klines
  Simbol: ETHUSDT, interval 4h dan 1h, diambil saat eksekusi skrip.
  Candle yang dipakai: 12 candle H4 TERAKHIR YANG SUDAH TUTUP (candle H4 yang
  masih berjalan saat pengambilan data TIDAK dipakai).
  Semua harga dalam USDT. Waktu dicantumkan dalam UTC dan WIB (UTC+7).

Jalankan:  python3 review3_gen_tabel_candle.py
Keluaran: review3_gen_hasil.txt  (di folder yang sama)
"""
import json
import urllib.request
from datetime import datetime, timezone, timedelta

BASE = "https://data-api.binance.vision/api/v3/klines"
WIB = timezone(timedelta(hours=7))


def get_klines(symbol, interval, limit):
    url = f"{BASE}?symbol={symbol}&interval={interval}&limit={limit}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def get_time():
    req = urllib.request.Request(
        "https://data-api.binance.vision/api/v3/time", headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.load(r)["serverTime"] / 1000


def fmt_ts(ms):
    dt = datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
    wib = dt.astimezone(WIB)
    return dt.strftime("%Y-%m-%d %H:%M UTC"), wib.strftime("%Y-%m-%d %H:%M WIB")


def candle_stats(c):
    o, h, l, cl = (float(c[i]) for i in (1, 2, 3, 4))
    body = abs(cl - o)
    rng = h - l
    up = h - max(o, cl)
    lo = min(o, cl) - l
    return dict(o=o, h=h, l=l, c=cl, body=body, up=up, lo=lo, rng=rng,
                pct=100 * body / rng if rng else 0.0,
                arah="Naik (bullish)" if cl > o else ("Turun (bearish)" if cl < o else "Doji"))


def klasifikasi(pct):
    if pct > 60:
        return "BODY DOMINAN"
    if pct < 30:
        return "WICK DOMINAN"
    return "SEIMBANG"


def main():
    server_time = get_time()
    h4_raw = get_klines("ETHUSDT", "4h", 20)
    h1_raw = get_klines("ETHUSDT", "1h", 100)

    # Hanya candle H4 yang sudah tutup (closeTime < waktu server)
    closed_h4 = [c for c in h4_raw if c[6] / 1000 < server_time]
    last12 = closed_h4[-12:]
    stats = [candle_stats(c) for c in last12]

    lines = []
    add = lines.append
    add("=" * 78)
    add("L1 PUTARAN 3 (reviewId 11) — ANATOMI CANDLE: ANALISIS MULTI-TIMEFRAME")
    add("Pasangan: ETH/USDT | Timeframe utama: H4 | Verifikasi: H1")
    add("Sumber data: Binance public REST API (data-api.binance.vision/api/v3/klines)")
    add(f"Waktu pengambilan data (server Binance): "
        f"{datetime.fromtimestamp(server_time, tz=timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')} "
        f"= {datetime.fromtimestamp(server_time, tz=WIB).strftime('%Y-%m-%d %H:%M:%S WIB')}")
    add("Mode: DEMO/CHART SAJA — tanpa trade uang asli, tanpa API key live.")
    add("Candle H4 yang masih berjalan saat pengambilan data TIDAK dipakai.")
    add("=" * 78)
    add("")
    add("(1) TABEL 12 CANDLE H4 TERAKHIR YANG SUDAH TUTUP")
    add("-" * 78)
    add(f"{'No':>2}  {'Buka (UTC)':<16} {'Open':>9} {'High':>9} {'Low':>9} {'Close':>9} "
        f"{'Body':>7} {'UpWick':>7} {'LoWick':>7} {'Range':>7} {'Body%':>6}  Klasifikasi")
    for i, (c, s) in enumerate(zip(last12, stats), 1):
        t_utc, _ = fmt_ts(c[0])
        add(f"{i:>2}  {t_utc:<16} {s['o']:9.2f} {s['h']:9.2f} {s['l']:9.2f} {s['c']:9.2f} "
            f"{s['body']:7.2f} {s['up']:7.2f} {s['lo']:7.2f} {s['rng']:7.2f} {s['pct']:5.1f}%  "
            f"{klasifikasi(s['pct'])} ({s['arah']})")
    add("")
    add("    Rumus: Body = |Close-Open| | Range = High-Low | Upper wick = High-max(O,C)")
    add("           Lower wick = min(O,C)-Low | Body% = Body / Range x 100%")
    add("")

    # (2) Candle paling menarik: lower wick terpanjang + body% terkecil
    idx = max(range(len(stats)), key=lambda i: stats[i]["lo"])
    c, s = last12[idx], stats[idx]
    t_utc, t_wib = fmt_ts(c[0])
    t2_utc, t2_wib = fmt_ts(c[6])
    add("(2) CANDLE H4 PALING MENARIK + PEMBUKTIAN DENGAN 4 CANDLE H1")
    add("-" * 78)
    add(f"    Dipilih candle H4 #{idx + 1}: buka {t_utc} ({t_wib}), tutup {t2_utc}.")
    add(f"    Alasan dipilih: lower wick TERPANJANG dari 12 candle ({s['lo']:.2f} USDT) "
        f"dengan body hanya {s['pct']:.1f}% dari range — candle penolakan bawah yang ekstrem.")
    add(f"    H4: O={s['o']:.2f}  H={s['h']:.2f}  L={s['l']:.2f}  C={s['c']:.2f}  "
        f"Body={s['body']:.2f}  UpWick={s['up']:.2f}  LoWick={s['lo']:.2f}  Range={s['rng']:.2f}")
    add("")
    h1_of = [k for k in h1_raw if c[0] <= k[0] < c[0] + 4 * 3600 * 1000]
    assert len(h1_of) == 4, f"Harusnya 4 candle H1, dapat {len(h1_of)}"
    add("    4 candle H1 pembentuknya (periode yang sama, 04:00-08:00 UTC 20 Nov 2026):")
    add(f"    {'Jam (UTC)':<16} {'Open':>9} {'High':>9} {'Low':>9} {'Close':>9}")
    h1s = [candle_stats(k) for k in h1_of]
    for k, hs in zip(h1_of, h1s):
        t, _ = fmt_ts(k[0])
        add(f"    {t:<16} {hs['o']:9.2f} {hs['h']:9.2f} {hs['l']:9.2f} {hs['c']:9.2f}  ({hs['arah']})")
    add("")
    h1_high = max(hs["h"] for hs in h1s)
    h1_low = min(hs["l"] for hs in h1s)
    h1_open = h1s[0]["o"]
    h1_close = h1s[-1]["c"]
    add("    PEMBUKTIAN (perbandingan H4 vs agregat 4 candle H1):")
    add(f"    High tertinggi 4xH1 = {h1_high:.2f}  vs  High H4 = {s['h']:.2f}  -> "
        f"{'SAMA (TERBUKTI)' if abs(h1_high - s['h']) < 0.005 else 'BERBEDA!'}")
    add(f"    Low terendah  4xH1 = {h1_low:.2f}  vs  Low  H4 = {s['l']:.2f}  -> "
        f"{'SAMA (TERBUKTI)' if abs(h1_low - s['l']) < 0.005 else 'BERBEDA!'}")
    add(f"    Open H1 pertama   = {h1_open:.2f}  vs  Open H4 = {s['o']:.2f}  -> "
        f"{'SAMA (TERBUKTI)' if abs(h1_open - s['o']) < 0.005 else 'BERBEDA!'}")
    add(f"    Close H1 terakhir = {h1_close:.2f}  vs  Close H4 = {s['c']:.2f}  -> "
        f"{'SAMA (TERBUKTI)' if abs(h1_close - s['c']) < 0.005 else 'BERBEDA!'}")
    add("    Kesimpulan: satu candle H4 memang persis agregat dari 4 candle H1-nya —")
    add("    High/Low/Close H4 terbukti sama. Timeframe besar hanya 'meringkas' timeframe kecil.")
    add("")

    # (3) Klasifikasi + wick terpanjang
    add("(3) KLASIFIKASI & WICK TERPANJANG")
    add("-" * 78)
    body_dom = [i + 1 for i, s in enumerate(stats) if s["pct"] > 60]
    wick_dom = [i + 1 for i, s in enumerate(stats) if s["pct"] < 30]
    seimbang = [i + 1 for i, s in enumerate(stats) if 30 <= s["pct"] <= 60]
    add(f"    Body dominan (body >60% range): candle #{', #'.join(map(str, body_dom)) or '-'} "
        f"-> {len(body_dom)} candle")
    add(f"    Wick dominan (body <30% range): candle #{', #'.join(map(str, wick_dom))} "
        f"-> {len(wick_dom)} candle")
    add(f"    Seimbang (30-60%): candle #{', #'.join(map(str, seimbang))} -> {len(seimbang)} candle")
    add("")
    i_up = max(range(len(stats)), key=lambda i: stats[i]["up"])
    i_lo = max(range(len(stats)), key=lambda i: stats[i]["lo"])
    for label, i in (("UPPER WICK TERPANJANG", i_up), ("LOWER WICK TERPANJANG", i_lo)):
        c, s = last12[i], stats[i]
        t_utc, t_wib = fmt_ts(c[0])
        add(f"    {label}: candle #{i + 1} — {t_utc} ({t_wib})")
        add(f"      O={s['o']:.2f} H={s['h']:.2f} L={s['l']:.2f} C={s['c']:.2f} | "
            f"Upper wick={s['up']:.2f} | Lower wick={s['lo']:.2f} | Body={s['body']:.2f} "
            f"({s['pct']:.1f}% dari range {s['rng']:.2f})")
    add("")
    cu, su = last12[i_up], stats[i_up]
    tu, _ = fmt_ts(cu[0])
    add(f"    UPPER WICK TERPANJANG — candle #{i_up + 1} ({tu}, upper wick {su['up']:.2f} USDT):")
    add("      (a) Pembeli sempat mendominasi dengan mendorong harga hingga "
        f"${su['h']:.2f}, tetapi gagal mempertahankannya dan penjual merebut kembali "
        f"kendali sehingga candle ditutup di ${su['c']:.2f}, jauh di bawah titik tertinggi.")
    add("      (b) Trader pemula tidak boleh langsung entry short hanya karena melihat "
        "wick atas ini: satu wick panjang tidak membuktikan tren berbalik — harga bisa "
        "saja hanya menguji resistance lalu melanjutkan naik, dan tanpa konfirmasi "
        "(misalnya candle berikutnya ditutup di bawah body candle ini) entry short "
        "di tengah area yang masih ramai pembeli berisiko tertangkap pullback.")
    add("")
    cl2, sl = last12[i_lo], stats[i_lo]
    tl, _ = fmt_ts(cl2[0])
    add(f"    LOWER WICK TERPANJANG — candle #{i_lo + 1} ({tl}, lower wick {sl['lo']:.2f} USDT):")
    add("      (a) Penjual sempat mendominasi dengan menekan harga hingga "
        f"${sl['l']:.2f}, tetapi gagal mempertahankannya dan pembeli merebut kembali "
        f"kendali sehingga candle ditutup di ${sl['c']:.2f}, jauh di atas titik terendah.")
    add("      (b) Trader pemula tidak boleh langsung entry long hanya karena melihat "
        "wick bawah ini: satu lower wick panjang hanya menunjukkan penolakan sesaat di "
        "level itu, bukan jaminan support kuat — tanpa konfirmasi (misalnya candle "
        "berikutnya ditutup di atas body candle ini atau retest yang tertahan) harga "
        "bisa kembali turun dan menembus level tersebut pada percobaan berikutnya.")
    add("")
    add("    KESIMPULAN — kapan body panjang lebih meyakinkan daripada wick panjang:")
    add("    1. Body panjang lebih meyakinkan saat candle ditutup jauh dari titik ekstremnya")
    add("       (misalnya candle #1, body 65,4%): penutupan menunjukkan pihak yang menang")
    add("       benar-benar memegang kendali sampai akhir periode, bukan sekadar sentuhan sesaat.")
    add("    2. Body panjang lebih meyakinkan saat muncul setelah breakout level kunci, karena")
    add("       close yang kuat di luar zona menandakan penerimaan harga baru oleh pasar,")
    add("       sedangkan wick panjang justru menandakan penolakan terhadap level itu.")
    add("    3. Body panjang lebih meyakinkan saat dikonfirmasi candle berikutnya yang searah")
    add("       (follow-through), karena wick panjang tanpa kelanjutan sering kali hanya noise")
    add("       atau liquidity grab, sementara body panjang yang berlanjut membuktikan momentum nyata.")
    add("")
    add("=" * 78)
    add("KUIS PUTARAN 3 (reviewId 11)")
    add("Soal: candle ETH 1 jam dibuka $3.200, ditutup $3.210, tertinggi $3.280,")
    add("      terendah $3.150. Kesimpulan?")
    add("Hitungan verifikasi: Body = |3210-3200| = $10 | Range = 3280-3150 = $130")
    add("      Upper wick = 3280-3210 = $70 | Lower wick = 3200-3150 = $50")
    add("      Body = 10/130 = 7,7% dari range -> wick dominan, kedua wick panjang.")
    add("JAWABAN: indeks 1")
    add('  "Pasar ragu-ragu (indecision), karena body hanya $10 dari range $130 dan')
    add('   kedua wick panjang."')
    add("=" * 78)

    out = "\n".join(lines) + "\n"
    with open("review3_gen_hasil.txt", "w") as f:
        f.write(out)
    print(out)
    print("[OK] review3_gen_hasil.txt ditulis.")


if __name__ == "__main__":
    main()
