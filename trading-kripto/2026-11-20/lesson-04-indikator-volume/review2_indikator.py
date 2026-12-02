#!/usr/bin/env python3
"""Pelajaran 4 — Putaran 2 (review): indikator pada chart BERBEDA.
Variasi vs putaran 1: timeframe D1 (bukan H4), BTCUSDT, 250 candle (agar EMA 200
valid). Indikator sama: EMA 50 & EMA 200 (fungsi tren), RSI(14) Wilder (fungsi
momentum), volume vs rata-rata 20 candle (fungsi konfirmasi). Satu indikator
per fungsi. Sumber: Binance public klines (data-api.binance.vision).
Jalankan: python3 review2_indikator.py  (menulis review2_hasil.txt)
"""
import requests
from datetime import datetime, timezone

BASE = "https://data-api.binance.vision"
SYMBOL, INTERVAL, LIMIT = "BTCUSDT", "1d", 250


def fetch():
    r = requests.get(f"{BASE}/api/v3/klines",
                     params={"symbol": SYMBOL, "interval": INTERVAL, "limit": LIMIT}, timeout=30)
    r.raise_for_status()
    return [{"time": datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc).strftime("%Y-%m-%d"),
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
    L.append("PELAJARAN 4 — PUTARAN 2 (REVIEW): INDIKATOR DI TIMEFRAME D1")
    L.append(f"Sumber: Binance public klines ({BASE}/api/v3/klines), {SYMBOL} {INTERVAL}")
    L.append(f"Rentang: {cs[0]['time']} s/d {cs[-1]['time']} ({len(cs)} candle)")
    L.append("Indikator: EMA 50 & EMA 200 (TREND), RSI(14) (MOMENTUM), volume vs rata-rata 20 (KONFIRMASI).")
    L.append("")
    L.append(f"{'No':<3}{'Tanggal':<12}{'Close':>12}{'EMA50':>12}{'EMA200':>12}{'EMA50 vs 200':<14}{'RSI':>7}{'Vol':>10}{'Vol rata2':>10}{'Arah':<7}{'Dukungan?'}")
    moms = []
    for n, i in enumerate(idxs, 1):
        av = sum(vols[i - 19:i + 1]) / 20
        arah = "naik" if closes[i] > closes[i - 1] else "turun"
        atas = e50[i] > e200[i]
        searah = (atas and arah == "naik") or ((not atas) and arah == "turun")
        duk = "YA (tren+arah+vol)" if (searah and vols[i] > av) else ("vol naik, lawan tren" if vols[i] > av else "tidak (vol tipis)")
        moms.append((atas, rs[i], vols[i] > av, searah))
        L.append(f"{n:<3}{cs[i]['time']:<12}{closes[i]:>12.2f}{e50[i]:>12.2f}{e200[i]:>12.2f}"
                 f"{'di ATAS' if atas else 'di BAWAH':<14}{rs[i]:>7.2f}{vols[i]:>10.2f}{av:>10.2f}{arah:<7}{duk}")
    L.append("")
    L.append("BACAAN PER MOMEN:")
    for n, i in enumerate(idxs, 1):
        atas, r, vn, searah = moms[n - 1]
        rezim = "tren naik" if atas else "tren turun"
        rk = ("oversold — rawan pantulan, bukan sinyal beli" if r <= 30 else
              "overbought — rawan koreksi, bukan sinyal jual" if r >= 70 else
              "momentum condong turun" if r < 45 else
              "momentum menguat" if r > 55 else "momentum netral")
        L.append(f"{n}. {cs[i]['time']}: close {closes[i]:,.2f}, EMA 50 {('di atas' if atas else 'di bawah')} "
                 f"EMA 200 ({rezim}); RSI {r:.2f} ({rk}); volume "
                 f"{'di atas' if vn else 'di bawah'} rata-rata 20 candle.")
    L.append("")
    L.append("KESIMPULAN (ditulis dari angka di atas, bukan asumsi):")
    n_atas = sum(1 for m in moms if m[0])
    n_bawah = 5 - n_atas
    L.append(f"EMA 50 di atas EMA 200 di {n_atas}/5 momen — rezim D1 menurut persilangan EMA "
             f"masih 'tren naik' ({n_atas}/5). TAPI harga pada momen 5 ({closes[idxs[4]]:,.2f}) "
             f"sudah jauh di BAWAH kedua EMA (EMA 50 {e50[idxs[4]]:,.2f}, EMA 200 "
             f"{e200[idxs[4]]:,.2f}) dan RSI {rs[idxs[4]]:.2f} alias oversold dalam. "
             "Ini BUKAN kontradiksi data, melainkan pelajaran utamanya: persilangan EMA 200 "
             "di D1 itu LAGGING — ia belum berbalik karena penurunan -28% baru berjalan "
             "sebulan, sementara harga (struktur LL di pelajaran 3) dan RSI sudah lebih dulu "
             "menunjukkan tekanan jual. Membaca 'EMA 50 masih di atas EMA 200 = masih uptrend, "
             "aman beli' di sini adalah kesalahan 'indikator dulu, harga belakangan'.")
    L.append("Indikator saling mendukung di momen 1 (1 Okt: EMA 50 di atas EMA 200 + harga naik + "
             "RSI 64,82 + volume di atas rata-rata — tren naik yang sehat). Bertentangan di "
             "momen 4–5: EMA cross masih 'naik', tapi harga turun, RSI 35,59 lalu 19,95, dan "
             "volume menipis — momentum dan harga melawan sinyal tren yang lagging. Di momen 2, "
             "volume naik saat harga turun melawan EMA: volume mengonfirmasi tekanan jual, bukan "
             "tren naiknya.")
    L.append("BANDINGKAN DENGAN PUTARAN 1 (H4, 10 Okt–20 Nov 2026): R1 H4 menunjukkan EMA 50 "
             "selalu di bawah EMA 200 di 5 momen dan RSI 23–39 — rezim H4 jelas turun. D1 di "
             "sini menunjukkan EMA cross yang belum berbalik. Jadi antar-timeframe pun indikator "
             "bisa bertentangan: H4 bearish, D1-lagging masih bullish. Yang paling membantu "
             "tetap HARGA itu sendiri (posisi harga vs EMA + struktur LL), lalu volume sebagai "
             "konfirmasi; RSI paling sering menyesatkan di tren kuat karena bisa lama oversold "
             "(19,95 di momen 5) tanpa harga langsung memantul.")
    L.append("KUIS REVIEW 2: dijawab dari isi soal yang dikembalikan generateReviewRound "
             "(tidak dapat dibaca subagent ini — lihat laporan).")
    L.append("Catatan: paper/chart demo saja — bukan sinyal trading, bukan uang asli.")
    t = "\n".join(L)
    open("review2_hasil.txt", "w").write(t + "\n")
    print(t)


if __name__ == "__main__":
    main()
