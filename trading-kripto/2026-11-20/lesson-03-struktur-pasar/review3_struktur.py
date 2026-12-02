#!/usr/bin/env python3
"""Pelajaran 3 — Putaran 3 (review): HH/HL/LH/LL pada ASET BERBEDA.
Variasi vs putaran 1 (BTCUSDT D1) dan 2 (BTCUSDT H4): ETHUSDT D1, 60 candle.
Tujuan: membuktikan konsep struktur pasar berlaku lintas aset — ETH sedang
jatuh lebih dalam dari BTC atau tidak? Sumber: Binance public klines
(data-api.binance.vision). Metode: fractal 1-candle, label HH/LH dan HL/LL.
Paper/chart demo saja.
Jalankan: python3 review3_struktur.py  (menulis review3_hasil.txt)
"""
import requests
from datetime import datetime, timezone

BASE = "https://data-api.binance.vision"
SYMBOL, INTERVAL, LIMIT = "ETHUSDT", "1d", 60


def fetch():
    r = requests.get(f"{BASE}/api/v3/klines",
                     params={"symbol": SYMBOL, "interval": INTERVAL, "limit": LIMIT}, timeout=30)
    r.raise_for_status()
    return [{"time": datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc).strftime("%Y-%m-%d"),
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
    ll_n = 5 - hl
    lh_n = 5 - hh
    chg = (cs[-1]["close"] / cs[0]["close"] - 1) * 100
    L = []
    L.append("PELAJARAN 3 — PUTARAN 3 (REVIEW): STRUKTUR PASAR ETHUSDT D1")
    L.append(f"Sumber: Binance public klines ({BASE}/api/v3/klines), {SYMBOL} {INTERVAL}")
    L.append(f"Rentang: {cs[0]['time']} s/d {cs[-1]['time']} ({len(cs)} candle, candle terakhir masih berjalan)")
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
             f"dalam {len(cs)} candle D1. Dari 5 swing high terakhir, {hh} HH ({lh_n} LH); "
             f"dari 5 swing low terakhir, {hl} HL ({ll_n} LL).")
    if ll_n >= 3 and lh_n >= 3:
        L.append("Struktur ETH D1: DOWNTREND — LL dan LH mendominasi, sama seperti BTC di "
                 "putaran 1 dan 2. Konfirmasi lintas aset: penurunan ini pasar kripto secara "
                 "luas, bukan masalah spesifik BTC.")
        L.append(f"Level kunci: LH terakhir di {lh[-1][1]:,.2f} USDT (swing high {lh[-1][0]}). "
                 "Close D1 di atas level itu = struktur rusak dan kesimpulan berubah; "
                 "selama belum terjadi, pantulan ETH adalah LH potensial.")
    elif hl >= 3 and hh >= 3:
        L.append("Struktur ETH D1: UPTREND — HH/HL berulang. Ini BERBEDA dengan BTC (downtrend "
                 "di putaran 1–2): ETH relatif lebih kuat. Divergensi antar aset seperti ini "
                 "adalah informasi — tapi bukan alasan melawan tren BTC tanpa konfirmasi.")
        L.append(f"Level kunci: HL terakhir di {ll[-1][1]:,.2f} USDT; close D1 di bawahnya "
                 "membatalkan struktur naik ETH.")
    else:
        L.append("Struktur ETH D1: SIDEWAYS/TRANSISI — pola bercampur, berbeda dari BTC yang "
                 "downtrend jelas di putaran 1–2. ETH melemah tapi belum mencetak struktur "
                 "turun yang bersih.")
        L.append(f"Level kunci: swing low terakhir {ll[-1][1]:,.2f} dan swing high terakhir "
                 f"{lh[-1][1]:,.2f} USDT; jebol salah satunya dengan close D1 menentukan arah.")
    L.append("")
    L.append("BANDINGKAN DENGAN PUTARAN 1 & 2 (BTCUSDT):")
    L.append("R1 BTC D1: -28,54%, 5/5 LL, 3/5 LH -> downtrend, invalidasi 81.196,01. "
             "R2 BTC H4: -23,04%, 4/5 LL, 5/5 LH -> downtrend, invalidasi 62.341,94. "
             "R3 ETH D1 ini menguji apakah struktur yang sama berlaku di aset lain. "
             "Pelajaran: HH/HL/LH/LL adalah bahasa universal struktur pasar — cara bacanya "
             "sama di BTC, ETH, atau aset apa pun; yang berbeda hanya level dan kecepatannya.")
    L.append("KUIS REVIEW 3: dijawab dari isi soal yang dikembalikan generateReviewRound "
             "(tidak dapat dibaca subagent ini — lihat laporan).")
    L.append("Catatan: paper/chart demo saja — bukan sinyal trading, bukan uang asli.")
    t = "\n".join(L)
    open("review3_hasil.txt", "w").write(t + "\n")
    print(t)


if __name__ == "__main__":
    main()
