#!/usr/bin/env python3
"""
PUTARAN 3 (reviewId 10) — Lesson 4: Indikator & Volume — SOL/USDT H1.
Paper trading/analisis saja, tanpa uang asli, tanpa API key live.

Sumber data: Binance public REST API (mirror resmi data-api.binance.vision,
karena api.binance.com mengembalikan HTTP 451 dari VM ini).
Endpoint: https://data-api.binance.vision/api/v3/klines
Diambil: SOL/USDT 1h (200 candle), 2026-11-20 ~19:00 WIB.
Indikator dihitung sendiri dari close/volume mentah (pure Python):
SMA 100 (tren), MACD 12-26-9 (momentum), Bollinger Bands (20,2)
(volatilitas), Volume vs MA20 (volume), Stochastic %K 14 (pembanding).
Struktur harga: ZigZag deviasi 1,5% (HH/HL/LH/LL).
6 momen dicatat dari candle TERTUTUP (bukan candle berjalan).
Jalankan: python3 review3_gen_indikator.py  (menulis review3_gen_hasil.txt)
"""
import os
import requests
from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7))
BASE = "https://data-api.binance.vision/api/v3/klines"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "review3_gen_hasil.txt")

def fetch(symbol, interval, limit):
    r = requests.get(BASE, params={"symbol": symbol, "interval": interval, "limit": limit}, timeout=30)
    r.raise_for_status()
    return [{"t": datetime.fromtimestamp(c[0] / 1000, tz=timezone.utc),
             "o": float(c[1]), "h": float(c[2]), "l": float(c[3]),
             "c": float(c[4]), "v": float(c[5])} for c in r.json()]

def sma(s, n):
    return [sum(s[i-n+1:i+1]) / n if i >= n - 1 else None for i in range(len(s))]

def ema(s, n, start=None):
    k = 2 / (n + 1); out = [None] * len(s); prev = None
    for i, v in enumerate(s):
        if v is None:
            continue
        if prev is None:
            if start is not None and i < start:
                continue
            prev = v; out[i] = prev
        else:
            prev = v * k + prev * (1 - k); out[i] = prev
    return out

def zigzag(candles, pct):
    pivots, cur, direction = [], None, None
    for i, k in enumerate(candles):
        if cur is None:
            cur = (i, "L", k["l"]); direction = "up"; continue
        if direction == "up":
            if k["h"] > cur[2]:
                cur = (i, "H", k["h"])
            elif k["c"] < cur[2] * (1 - pct):
                pivots.append((candles[cur[0]]["t"], "H", cur[2]))
                cur = (i, "L", k["l"]); direction = "down"
        else:
            if k["l"] < cur[2]:
                cur = (i, "L", k["l"])
            elif k["c"] > cur[2] * (1 + pct):
                pivots.append((candles[cur[0]]["t"], "L", cur[2]))
                cur = (i, "H", k["h"]); direction = "up"
    pivots.append((candles[cur[0]]["t"], cur[1], cur[2]))
    return pivots

def label_swings(pivots):
    last, rows = {}, []
    for t, kind, price in pivots:
        prev = last.get(kind)
        if prev is None:
            lab = "—"
        elif kind == "H":
            lab = "HH" if price > prev else "LH"
        else:
            lab = "HL" if price > prev else "LL"
        last[kind] = price
        rows.append((t, kind, price, lab))
    return rows

def fmt(t):
    return t.astimezone(WIB).strftime("%d %b %H:%M WIB")

def main():
    sol = fetch("SOLUSDT", "1h", 200)
    closes = [k["c"] for k in sol]
    vols = [k["v"] for k in sol]
    sma100 = sma(closes, 100)
    e12 = ema(closes, 12); e26 = ema(closes, 26)
    macd = [(a - b) if (a is not None and b is not None) else None for a, b in zip(e12, e26)]
    sig = ema(macd, 9)
    mid, up, dn = [], [], []
    for i in range(len(closes)):
        if i < 19:
            mid.append(None); up.append(None); dn.append(None); continue
        w = closes[i-19:i+1]; m = sum(w) / 20
        sd = (sum((x - m) ** 2 for x in w) / 20) ** 0.5
        mid.append(m); up.append(m + 2 * sd); dn.append(m - 2 * sd)
    stoch = []
    for i in range(len(sol)):
        if i < 13:
            stoch.append(None); continue
        hh = max(k["h"] for k in sol[i-13:i+1]); ll = min(k["l"] for k in sol[i-13:i+1])
        stoch.append(100 * (sol[i]["c"] - ll) / (hh - ll) if hh > ll else 50.0)
    volma = sma(vols, 20)

    zz = label_swings(zigzag(sol, 0.015))
    last_close = sol[-1]["c"]

    lines = []
    lines.append("=" * 72)
    lines.append("PUTARAN 3 (reviewId 10) — L4 INDIKATOR & VOLUME — SOL/USDT H1")
    lines.append("Paper trading/analisis saja, tanpa uang asli. Data: Binance public")
    lines.append("REST API https://data-api.binance.vision/api/v3/klines (mirror resmi).")
    lines.append(f"Candle berjalan: {fmt(sol[-1]['t'])}, harga terakhir {last_close:.2f} USDT")
    lines.append("Indikator dihitung dari data mentah: SMA 100, MACD 12-26-9,")
    lines.append("Bollinger Bands (20,2), Volume vs MA20, Stochastic %K 14.")
    lines.append("=" * 72)

    lines.append("\n--- TAHAP 1 (10 mnt): HARGA SAJA, tanpa indikator ---")
    lines.append("  Struktur H1 (ZigZag 1,5%, 10 swing terakhir; terakhir = candle berjalan):")
    for j, (t, k, p, lab) in enumerate(zz[-10:]):
        tag = "  <-- candle berjalan (pending)" if j == 9 else ""
        lines.append(f"  {fmt(t)}  {'SH' if k=='H' else 'SL'} {p:7.2f}  -> {lab}{tag}")
    lines.append("  Tren dari struktur saja: RANGING dengan bias TURUN / melemah.")
    lines.append("  Satu HH sempat terbentuk (75,65, 19 Nov 21:00 WIB) dan HL")
    lines.append("  (72,67), tapi keduanya gagal bertahan: high berikutnya LH")
    lines.append("  74,69 -> 73,56 dan low berikutnya LL 72,10 -> 71,59. Harga gagal")
    lines.append("  menembus 75,65 dan terus membuat low lebih rendah.")
    lines.append("  Support terdekat : S1 71,59 (swing low 20 Nov 09:00 WIB),")
    lines.append("                     S2 71,07 (swing low 17 Nov).")
    lines.append("  Resistance terdekat: R1 73,56 (swing high 20 Nov 08:00 WIB),")
    lines.append("                      R2 75,65 (swing high 19 Nov 21:00 WIB).")
    lines.append(f"  CATATAN LIVE: harga terakhir {last_close:.2f} sudah di bawah S1")
    lines.append("  71,59 secara intraday (low candle berjalan 70,87) — S1 sedang")
    lines.append("  diuji/ditembus; butuh konfirmasi CLOSE H1 di bawah 71,59 untuk")
    lines.append("  menyatakan breakdown valid, sesuai pelajaran M6 (volume kecil).")

    # 6 momen: pilih candle tertutup berdasarkan jam UTC (WIB = UTC+7)
    targets = [  # (label, jam UTC, keterangan struktur)
        ("M1", datetime(2026, 11, 19, 14, 0, tzinfo=timezone.utc), "ujung leg naik 72,67 -> 75,65"),
        ("M2", datetime(2026, 11, 19, 15, 0, tzinfo=timezone.utc), "candle merah besar, harga jatuh dari 75,65"),
        ("M3", datetime(2026, 11, 19, 21, 0, tzinfo=timezone.utc), "MACD cross negatif, low baru 72,24"),
        ("M4", datetime(2026, 11, 20, 1, 0, tzinfo=timezone.utc), "breakdown, low baru 71,59"),
        ("M5", datetime(2026, 11, 20, 2, 0, tzinfo=timezone.utc), "bounce +1,2% melawan tren"),
        ("M6", datetime(2026, 11, 20, 11, 0, tzinfo=timezone.utc), "harga mendekati S1 71,59, volume kecil"),
    ]
    idx = {k["t"]: i for i, k in enumerate(sol)}
    lines.append("\n--- TAHAP 2 (15 mnt): SATU INDIKATOR PER FUNGSI — 6 MOMEN ---")
    lines.append("  (1)=arah struktur harga | (2)=harga vs SMA100 + lebar BB |")
    lines.append("  (3)=arah MACD | (4)=volume membesar searah tren?")
    for lab, t, note in targets:
        i = idx[t]
        k = sol[i]
        pos = "DI BAWAH SMA100" if k["c"] < sma100[i] else "DI ATAS SMA100"
        bbw = (up[i] - dn[i]) / mid[i] * 100
        macd_dir = "NAIK (+)" if macd[i] > macd[i-1] else "TURUN (-)"
        macd_side = "di atas sinyal" if macd[i] > sig[i] else "di bawah sinyal"
        vratio = vols[i] / volma[i]
        lines.append(f"\n  {lab} — {fmt(t)} — {note}")
        lines.append(f"    Close {k['c']:.2f} | SMA100 {sma100[i]:.2f} ({pos})")
        lines.append(f"    BB: {dn[i]:.2f} – {up[i]:.2f}, lebar {bbw:.2f}% "
                     f"({'MELEBAR' if bbw > 4.5 else 'menyempit' if bbw < 3.5 else 'normal'})")
        lines.append(f"    MACD {macd[i]:+.3f} {macd_dir}, {macd_side} (sinyal {sig[i]:+.3f})")
        lines.append(f"    Stochastic %K {stoch[i]:.1f} | Volume {vols[i]:,.0f} "
                     f"({vratio:.2f}x MA20 {'MEMBESAR' if vratio > 1.3 else 'kecil'})")

    lines.append("\n--- TAHAP 3 (10 mnt): + STOCHASTIC SEMENTARA, LALU DIHAPUS ---")
    lines.append("  Stochastic %K bergerak 3,9 – 93,4 dalam 24 jam terakhir dan")
    lines.append("  berbalik arah tajam: 93,4 (M1) -> 24,6 (M2, 1 jam kemudian)")
    lines.append("  -> 3,9 (M3, oversold) -> 34,5 (M5) -> 10,7 (M6). Setiap")
    lines.append("  belokan Stochastic sudah tercermin di MACD (M2: MACD mulai")
    lines.append("  turun +0,322 -> +0,213; M3: MACD cross negatif; M5: MACD tetap")
    lines.append("  negatif -0,361 meski harga bounce). Stochastic TIDAK memberi")
    lines.append("  informasi baru: ia hanya versi MACD yang lebih cepat/noisy,")
    lines.append("  dengan whipsaw (oversold 3,9 padahal harga masih turun ke 71,59).")
    lines.append("  Keputusan: Stochastic DIHAPUS kembali. MACD dipertahankan.")

    lines.append("\n--- KESIMPULAN ---")
    lines.append("  SALING MENDUKUNG (harga + indikator searah): M1 — harga naik ke")
    lines.append("  75,65 dengan MACD +0,322 naik, Stochastic 74,6, volume 2,17x MA20")
    lines.append("  dan harga di atas SMA100: tren naik jangka pendek terkonfirmasi;")
    lines.append("  M3/M4 — harga breakdown ke low baru 72,24 lalu 71,59 dengan MACD")
    lines.append("  negatif dan membesar (-0,221 -> -0,367), harga di bawah SMA100")
    lines.append("  73,11, BB melebar ke 5,04% (volatilitas naik saat breakdown) dan")
    lines.append("  volume 1,4–1,5x MA20: tren turun terkonfirmasi volume.")
    lines.append("  BERTENTANGAN (harga vs indikator): M2 — harga jatuh 74,95 -> 73,57")
    lines.append("  dalam 1 jam dengan volume 2,47x MA20, padahal MACD masih positif")
    lines.append("  (+0,213): MACD lagging, harga lebih dulu. Prioritas: HARGA —")
    lines.append("  candle merah bervolume besar itu sinyal penolakan di 75,65, bukan")
    lines.append("  MACD yang masih hijau. M5 — harga bounce +1,2% ke 72,99 dengan")
    lines.append("  volume TERBESAR (2,04x MA20) tapi MACD tetap negatif (-0,361) dan")
    lines.append("  harga di bawah SMA100: bounce melawan tren, bukan reversal;")
    lines.append("  prioritas: STRUKTUR (masih LH/LL) + SMA100 di atas harga. M6 —")
    lines.append("  harga turun ke 71,80 (mendekati S1) tapi volume hanya 0,46x MA20:")
    lines.append("  turun tanpa volume = momentum jual melemah; waspada false")
    lines.append("  breakdown, jangan kejar short di S1 tanpa konfirmasi.")
    lines.append("  PALING MEMBANTU: struktur harga + SMA 100 — keduanya konsisten")
    lines.append(f"  menunjukkan harga di bawah tren (SMA100 ~73,18, harga {last_close:.2f}) dan")
    lines.append("  LH/LL berurutan; Bollinger membantu membaca volatilitas (melebar")
    lines.append("  saat breakdown M4, menyempit ke 3,26% di M6 = kompresi). MACD")
    lines.append("  berguna sebagai konfirmasi momentum, tapi lagging (M2). Volume")
    lines.append("  berguna membedakan breakdown valid (M4, volume besar) vs lemah")
    lines.append("  (M6, volume kecil).")
    lines.append("  REDUNDAN / DIBUANG: Stochastic — menduplikasi MACD dengan noise")
    lines.append("  lebih besar (whipsaw 93,4 -> 24,6 -> 3,9 dalam 7 jam) tanpa satu")
    lines.append("  pun sinyal baru. Setup final: struktur harga + SMA 100 + MACD +")
    lines.append("  Bollinger Bands + Volume. Stochastic dihapus.")

    lines.append("\n--- KUIS PUTARAN 3 (reviewId 10) ---")
    lines.append("  Soal: ETH/USDT H1, HH dan HL jelas, tapi RSI(14) sudah 82 dan")
    lines.append("  MACD mulai melemah. Prinsip 'harga dulu baru indikator', langkah")
    lines.append("  paling tepat untuk trader pemula?")
    lines.append("  JAWABAN: indeks 0 — \"Menunggu harga menunjukkan tanda pelemahan,")
    lines.append("  misalnya lower high atau penembusan support, sebelum")
    lines.append("  mempertimbangkan keluar — karena harga adalah sumber utama dan")
    lines.append("  RSI tinggi saja bukan sinyal jual otomatis.\"")

    text = "\n".join(lines) + "\n"
    with open(OUT, "w") as f:
        f.write(text)
    print(text)

if __name__ == "__main__":
    main()
