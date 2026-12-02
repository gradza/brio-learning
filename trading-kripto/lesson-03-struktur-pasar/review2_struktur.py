#!/usr/bin/env python3
"""Pelajaran 3 — Putaran 2 (review): HH/HL/LH/LL pada chart BERBEDA.
Variasi vs putaran 1: timeframe H4 (bukan D1), BTCUSDT, 150 candle terakhir.
Tujuan: menguji konsep yang sama dari sudut lain + membandingkan hasilnya
dengan putaran 1 (D1). Sumber data: Binance public klines
(data-api.binance.vision — api.binance.com 451 dari lokasi VM ini).
Metode swing: fractal 1-candle, label HH/LH vs swing high sebelumnya,
HL/LL vs swing low sebelumnya. Paper/chart demo saja.
Jalankan: python3 review2_struktur.py  (menulis review2_hasil.txt)
"""
import requests
from datetime import datetime, timezone

BASE = "https://data-api.binance.vision"
SYMBOL, INTERVAL, LIMIT = "BTCUSDT", "4h", 150


def fetch():
    r = requests.get(f"{BASE}/api/v3/klines",
                     params={"symbol": SYMBOL, "interval": INTERVAL, "limit": LIMIT}, timeout=30)
    r.raise_for_status()
    return [{"time": datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M"),
             "open": float(k[1]), "high": float(k[2]), "low": float(k[3]),
             "close": float(k[4]), "volume": float(k[5])} for k in r.json()]


def swings(cs, n=1):
    hi, lo = [], []
    for i in range(n, len(cs) - n):
        h = cs[i]["high"]
        if all(h >= cs[j]["high"] for j in range(i - n, i + n + 1) if j != i):
            hi.append((i, cs[i]))
        lw = cs[i]["low"]
        if all(lw <= cs[j]["low"] for j in range(i - n, i + n + 1) if j != i):
            lo.append((i, cs[i]))
    return hi, lo


def label(sw, key, up, down):
    out, prev = [], None
    for _, c in sw:
        v = c[key]
        lab = "(awal)" if prev is None else (up if v > prev else (down if v < prev else "sama"))
        out.append((c["time"], v, lab))
        prev = v
    return out


def main():
    cs = fetch()
    hi, lo = swings(cs)
    lh = label(hi, "high", "HH", "LH")[-5:]
    ll = label(lo, "low", "HL", "LL")[-5:]
    hh = sum(1 for _, _, x in lh if x == "HH")
    hl = sum(1 for _, _, x in ll if x == "HL")
    chg = (cs[-1]["close"] / cs[0]["close"] - 1) * 100
    L = []
    L.append("PELAJARAN 3 — PUTARAN 2 (REVIEW): STRUKTUR PASAR DI TIMEFRAME H4")
    L.append(f"Sumber: Binance public klines ({BASE}/api/v3/klines), {SYMBOL} {INTERVAL}")
    L.append(f"Rentang: {cs[0]['time']} UTC s/d {cs[-1]['time']} UTC ({len(cs)} candle)")
    L.append("Metode: fractal 1-candle; label HH/LH dan HL/LL vs swing sejenis sebelumnya.")
    L.append("")
    L.append("5 SWING HIGH TERAKHIR:")
    for d, v, x in lh:
        L.append(f"  {d}  high {v:,.2f} USDT  -> {x}")
    L.append("5 SWING LOW TERAKHIR:")
    for d, v, x in ll:
        L.append(f"  {d}  low {v:,.2f} USDT  -> {x}")
    L.append("")
    L.append("KESIMPULAN:")
    L.append(f"Harga bergerak dari {cs[0]['close']:,.2f} ke {cs[-1]['close']:,.2f} ({chg:+.2f}%) "
             f"dalam {len(cs)} candle H4. Dari 5 swing high terakhir, {hh} HH; dari 5 swing low "
             f"terakhir, {hl} HL.")
    if hl <= 1 and hh <= 2:
        L.append("Struktur H4: DOWNTREND — Lower Low mendominasi dan Lower High berulang. "
                 "Konsisten dengan putaran 1 (D1): tren turun yang sama terlihat di dua "
                 "timeframe, jadi ini bukan noise H4 semata.")
        L.append(f"Level kunci: LH terakhir di {lh[-1][1]:,.2f} USDT (swing high {lh[-1][0]}). "
                 "Close H4 di atas level itu = struktur rusak (HH + potensi HL) dan kesimpulan "
                 "berubah. Selama belum terjadi, pantulan H4 adalah LH potensial.")
    elif hl >= 3 and hh >= 3:
        L.append("Struktur H4: UPTREND — HH/HL berulang. Ini BERBEDA dengan putaran 1 (D1, "
                 "downtrend): artinya H4 sedang pullback/rally di dalam tren turun D1. "
                 "Aturan top-down: jangan baca rally H4 sebagai pembalikan D1 sebelum "
                 "D1 mencetak HH + HL.")
        L.append(f"Level kunci: HL terakhir di {ll[-1][1]:,.2f} USDT. Close H4 di bawahnya "
                 "membatalkan struktur naik H4 dan menyelaraskan lagi dengan D1.")
    else:
        L.append("Struktur H4: SIDEWAYS/TRANSISI — pola bercampur. Dibanding putaran 1 (D1 "
                 "downtrend jelas), H4 yang sideways berarti tekanan jual D1 sedang "
                 "mereda di jangka pendek, tapi belum ada bukti pembalikan.")
        L.append(f"Level kunci: swing low terakhir {ll[-1][1]:,.2f} dan swing high terakhir "
                 f"{lh[-1][1]:,.2f} USDT; jebol salah satunya dengan close H4 menentukan arah.")
    L.append("")
    L.append("BANDINGKAN DENGAN PUTARAN 1 (D1, 60 candle, 22 Sep–20 Nov 2026):")
    L.append("R1 D1: harga -28,54%, 5/5 swing low = LL, 3/5 swing high = LH -> downtrend, "
             "invalidasi di LH 81.196,01 USDT. R2 H4 ini menguji apakah struktur yang sama "
             "terbaca di timeframe lebih rendah dan seberapa jauh level invalidasi H4 "
             "berada dari level D1. Pelajaran: timeframe rendah memberi sinyal lebih cepat "
             "tapi lebih berisik — keputusan tren tetap menunggu konfirmasi D1.")
    L.append("KUIS REVIEW 2: dijawab dari isi soal yang dikembalikan generateReviewRound "
             "(tidak dapat dibaca subagent ini — lihat laporan).")
    L.append("Catatan: paper/chart demo saja — bukan sinyal trading, bukan uang asli.")
    t = "\n".join(L)
    open("review2_hasil.txt", "w").write(t + "\n")
    print(t)


if __name__ == "__main__":
    main()
