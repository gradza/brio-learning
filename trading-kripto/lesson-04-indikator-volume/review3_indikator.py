#!/usr/bin/env python3
"""Pelajaran 4 — Putaran 3 (review): indikator pada ASET BERBEDA.
Variasi vs putaran 1 (BTCUSDT H4) dan 2 (BTCUSDT D1): ETHUSDT H4, 250 candle.
Indikator sama: EMA 50 & EMA 200 (fungsi TREND), RSI(14) Wilder (fungsi
MOMENTUM), volume vs rata-rata 20 candle (fungsi KONFIRMASI). Satu indikator
per fungsi. Sumber: Binance public klines (data-api.binance.vision).
Jalankan: python3 review3_indikator.py  (menulis review3_hasil.txt)
"""
import requests
from datetime import datetime, timezone

BASE = "https://data-api.binance.vision"
SYMBOL, INTERVAL, LIMIT = "ETHUSDT", "4h", 250


def fetch():
    r = requests.get(f"{BASE}/api/v3/klines",
                     params={"symbol": SYMBOL, "interval": INTERVAL, "limit": LIMIT}, timeout=30)
    r.raise_for_status()
    return [{"time": datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M"),
             "close": float(k[4]), "volume": float(k[5])} for k in r.json()]


def ema(closes, p):
    k = 2 / (p + 1)
    out = [None] * len(closes)
    prev = sum(closes[:p]) / p
    out[p - 1] = prev
    for i in range(p, len(closes)):
        prev = closes[i] * k + prev * (1 - k)
        out[i] = prev
    return out


def rsi(closes, p=14):
    out = [None] * len(closes)
    ag = sum(max(closes[i] - closes[i - 1], 0.0) for i in range(1, p + 1)) / p
    al = sum(max(closes[i - 1] - closes[i], 0.0) for i in range(1, p + 1)) / p
    out[p] = 100 - 100 / (1 + ag / al) if al else 100.0
    for i in range(p + 1, len(closes)):
        d = closes[i] - closes[i - 1]
        ag = (ag * (p - 1) + max(d, 0.0)) / p
        al = (al * (p - 1) + max(-d, 0.0)) / p
        out[i] = 100 - 100 / (1 + ag / al) if al else 100.0
    return out


def main():
    cs = fetch()
    closes = [c["close"] for c in cs]
    vols = [c["volume"] for c in cs]
    e50, e200, rs = ema(closes, 50), ema(closes, 200), rsi(closes)
    idxs = [199, 212, 225, 237, 249]
    L = []
    L.append("PELAJARAN 4 — PUTARAN 3 (REVIEW): INDIKATOR DI ETHUSDT H4")
    L.append(f"Sumber: Binance public klines ({BASE}/api/v3/klines), {SYMBOL} {INTERVAL}")
    L.append(f"Rentang: {cs[0]['time']} UTC s/d {cs[-1]['time']} UTC ({len(cs)} candle)")
    L.append("Indikator: EMA 50 & EMA 200 (TREND), RSI(14) (MOMENTUM), volume vs rata-rata 20 (KONFIRMASI).")
    L.append("")
    L.append(f"{'No':<3}{'Waktu (UTC)':<18}{'Close':>11}{'EMA50':>11}{'EMA200':>11}{'EMA50 vs 200':<14}{'RSI':>7}{'Vol':>11}{'Vol rata2':>11}{'Arah':<7}{'Dukungan?'}")
    moms = []
    for n, i in enumerate(idxs, 1):
        av = sum(vols[i - 19:i + 1]) / 20
        arah = "naik" if closes[i] > closes[i - 1] else "turun"
        atas = e50[i] > e200[i]
        searah = (atas and arah == "naik") or ((not atas) and arah == "turun")
        duk = "YA (tren+arah+vol)" if (searah and vols[i] > av) else ("vol naik, lawan tren" if vols[i] > av else "tidak (vol tipis)")
        moms.append((atas, rs[i], vols[i] > av, searah))
        L.append(f"{n:<3}{cs[i]['time']:<18}{closes[i]:>11.2f}{e50[i]:>11.2f}{e200[i]:>11.2f}"
                 f"{'di ATAS' if atas else 'di BAWAH':<14}{rs[i]:>7.2f}{vols[i]:>11.2f}{av:>11.2f}{arah:<7}{duk}")
    L.append("")
    L.append("BACAAN PER MOMEN:")
    for n, i in enumerate(idxs, 1):
        atas, r, vn, searah = moms[n - 1]
        rk = ("oversold — rawan pantulan, bukan sinyal beli" if r <= 30 else
              "overbought — rawan koreksi, bukan sinyal jual" if r >= 70 else
              "momentum condong turun" if r < 45 else
              "momentum menguat" if r > 55 else "momentum netral")
        L.append(f"{n}. {cs[i]['time']}: close {closes[i]:,.2f}, EMA 50 {('di atas' if atas else 'di bawah')} "
                 f"EMA 200; RSI {r:.2f} ({rk}); volume {'di atas' if vn else 'di bawah'} rata-rata 20.")
    L.append("")
    L.append("KESIMPULAN (dari angka di atas):")
    n_bawah = sum(1 for m in moms if not m[0])
    n_duk = sum(1 for n, m in enumerate(moms, 1)
                if m[3] and m[2])
    L.append(f"EMA 50 di bawah EMA 200 di {n_bawah}/5 momen; dukungan penuh (tren + arah harga + "
             f"volume) di {n_duk}/5 momen.")
    if n_bawah >= 4:
        L.append("Rezim ETH H4: TREN TURUN, sejalan dengan BTC H4 di putaran 1 — penurunan ini "
                 "menyeluruh di pasar kripto. RSI yang lama di bawah 40 di tren turun seperti ini "
                 "sekali lagi membuktikan RSI oversold bukan sinyal beli: ia hanya mengukur "
                 "kecepatan jatuh.")
    elif n_bawah == 0:
        L.append("Rezim ETH H4: TREN NAIK menurut EMA — BERBEDA dengan BTC H4 (turun) di putaran 1. "
                 "Divergensi antar aset: ETH relatif lebih kuat. Tapi harga dulu: cek apakah harga "
                 "benar-benar di atas kedua EMA, atau EMA cross-nya lagging seperti kasus BTC D1 "
                 "di putaran 2.")
    else:
        L.append("Rezim ETH H4: TRANSISI — EMA 50/200 berbalik arah di tengah rentang. Momen "
                 "transisi seperti ini paling berbahaya untuk dibaca dari satu indikator saja: "
                 "tunggu harga + struktur (pelajaran 3) mengonfirmasi arah baru.")
    L.append("BANDINGKAN DENGAN PUTARAN 1 & 2 (BTC): R1 BTC H4 — EMA 50 selalu di bawah EMA 200, "
             "RSI 23–39, dukungan penuh 1/5 momen. R2 BTC D1 — EMA cross lagging masih 'naik' "
             "sementara harga -28% dan RSI 19,95. R3 ETH H4 ini menutup lingkaran: indikator yang "
             "sama, dibaca dengan cara yang sama, di aset berbeda — dan yang paling membantu "
             "tetap HARGA (posisi harga vs EMA + struktur), dengan volume sebagai konfirmasi dan "
             "RSI hanya sebagai pengukur kecepatan. Satu indikator per fungsi membuat konflik "
             "antar indikator mudah dilacak sumbernya: tren vs momentum vs konfirmasi.")
    L.append("KUIS REVIEW 3: dijawab dari isi soal yang dikembalikan generateReviewRound "
             "(tidak dapat dibaca subagent ini — lihat laporan).")
    L.append("Catatan: paper/chart demo saja — bukan sinyal trading, bukan uang asli.")
    t = "\n".join(L)
    open("review3_hasil.txt", "w").write(t + "\n")
    print(t)


if __name__ == "__main__":
    main()
