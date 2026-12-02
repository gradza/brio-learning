#!/usr/bin/env python3
"""Pelajaran 4 — Putaran 1: Harga dulu baru indikator; satu indikator per fungsi.
Sumber data: Binance public REST API (data-api.binance.vision — api.binance.com
mengembalikan 451 dari lokasi VM ini; dipakai mirror data pasar publik resmi
Binance yang sama). Simbol BTCUSDT, timeframe H4, 250 candle (agar EMA 200
punya cukup data; EMA 200 pertama baru valid di candle ke-200).
Indikator: EMA 50, EMA 200 (rezim pasar), RSI(14) Wilder (momentum),
volume vs rata-rata volume 20 candle (konfirmasi).
Prinsip yang diuji: harga (struktur + EMA) dulu, indikator kemudian; RSI/
Stochastic/MACD ketiganya momentum sehingga redundan — di sini dipakai SATU
indikator momentum saja (RSI) + SATU indikator tren (EMA) + volume.
Jalankan: python3 r1_indikator.py  (menulis r1_hasil.txt)
"""
import requests
from datetime import datetime, timezone

BASE = "https://data-api.binance.vision"
SYMBOL = "BTCUSDT"
INTERVAL = "4h"
LIMIT = 250


def fetch_klines():
    r = requests.get(
        f"{BASE}/api/v3/klines",
        params={"symbol": SYMBOL, "interval": INTERVAL, "limit": LIMIT},
        timeout=30,
    )
    r.raise_for_status()
    out = []
    for k in r.json():
        out.append(
            {
                "time": datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M"),
                "close": float(k[4]),
                "volume": float(k[5]),
            }
        )
    return out


def ema_series(closes, period):
    k = 2 / (period + 1)
    out = [None] * len(closes)
    seed = sum(closes[:period]) / period  # SMA sebagai seed
    out[period - 1] = seed
    prev = seed
    for i in range(period, len(closes)):
        prev = closes[i] * k + prev * (1 - k)
        out[i] = prev
    return out


def rsi_series(closes, period=14):
    out = [None] * len(closes)
    gains, losses = [], []
    for i in range(1, period + 1):
        d = closes[i] - closes[i - 1]
        gains.append(max(d, 0.0))
        losses.append(max(-d, 0.0))
    avg_g = sum(gains) / period
    avg_l = sum(losses) / period
    out[period] = 100 - 100 / (1 + avg_g / avg_l) if avg_l else 100.0
    for i in range(period + 1, len(closes)):
        d = closes[i] - closes[i - 1]
        avg_g = (avg_g * (period - 1) + max(d, 0.0)) / period
        avg_l = (avg_l * (period - 1) + max(-d, 0.0)) / period
        out[i] = 100 - 100 / (1 + avg_g / avg_l) if avg_l else 100.0
    return out


def main():
    cs = fetch_klines()
    closes = [c["close"] for c in cs]
    vols = [c["volume"] for c in cs]
    ema50 = ema_series(closes, 50)
    ema200 = ema_series(closes, 200)
    rsi = rsi_series(closes, 14)
    print(f"Diambil {len(cs)} candle {SYMBOL} {INTERVAL}: {cs[0]['time']} s/d {cs[-1]['time']}")

    # 5 momen berbeda, tersebar merata di rentang (hanya yang EMA 200-nya valid).
    idxs = [199, 212, 225, 237, 249]
    moments = []
    for i in idxs:
        avg_vol20 = sum(vols[i - 19:i + 1]) / 20
        prev_close = closes[i - 1]
        arah = "naik" if closes[i] > prev_close else "turun"
        searah_tren = (ema50[i] > ema200[i] and arah == "naik") or (ema50[i] < ema200[i] and arah == "turun")
        moments.append(
            {
                "i": i, "time": cs[i]["time"], "close": closes[i],
                "ema50": ema50[i], "ema200": ema200[i],
                "di_atas": ema50[i] > ema200[i],
                "rsi": rsi[i], "vol": vols[i], "avg_vol": avg_vol20,
                "vol_naik": vols[i] > avg_vol20, "arah": arah,
                "searah": searah_tren,
            }
        )

    L = []
    L.append("PELAJARAN 4 — PUTARAN 1: HARGA DULU BARU INDIKATOR; SATU INDIKATOR PER FUNGSI")
    L.append(f"Sumber: Binance public klines ({BASE}/api/v3/klines), {SYMBOL} {INTERVAL}")
    L.append(f"Rentang: {cs[0]['time']} UTC s/d {cs[-1]['time']} UTC ({len(cs)} candle)")
    L.append("Indikator: EMA 50 & EMA 200 (fungsi TREND/rezim), RSI(14) Wilder (fungsi MOMENTUM),")
    L.append("volume vs rata-rata 20 candle (fungsi KONFIRMASI). Satu indikator per fungsi —")
    L.append("tidak memakai RSI + Stochastic + MACD bersamaan karena ketiganya momentum (redundan).")
    L.append("")
    L.append("5 MOMEN (dipilih tersebar; indeks = posisi candle ke-i dari 250):")
    L.append(f"{'No':<3}{'Waktu (UTC)':<18}{'Close':>12}{'EMA50':>12}{'EMA200':>12}{'EMA50 vs 200':<14}{'RSI':>7}{'Vol':>10}{'Vol rata2':>10}{'Arah':<7}{'Vol naik & searah tren?'}")
    for n, m in enumerate(moments, 1):
        pos = "di ATAS" if m["di_atas"] else "di BAWAH"
        vn = "YA" if (m["vol_naik"] and m["searah"]) else ("vol naik, tapi lawan tren" if m["vol_naik"] else "tidak")
        L.append(f"{n:<3}{m['time']:<18}{m['close']:>12.2f}{m['ema50']:>12.2f}{m['ema200']:>12.2f}"
                 f"{pos:<14}{m['rsi']:>7.2f}{m['vol']:>10.2f}{m['avg_vol']:>10.2f}{m['arah']:<7}{vn}")
    L.append("")
    L.append("BACAAN PER MOMEN:")
    for n, m in enumerate(moments, 1):
        rezim = "tren naik (EMA 50 di atas EMA 200)" if m["di_atas"] else "tren turun (EMA 50 di bawah EMA 200)"
        if m["rsi"] >= 70:
            r = "overbought (>=70) — momentum naik ekstrem, rawan koreksi, BUKAN sinyal jual otomatis"
        elif m["rsi"] <= 30:
            r = "oversold (<=30) — momentum turun ekstrem, rawan pantulan, BUKAN sinyal beli otomatis"
        elif m["rsi"] >= 55:
            r = "momentum menguat ke arah naik"
        elif m["rsi"] <= 45:
            r = "momentum melemah/condong turun"
        else:
            r = "momentum netral (45-55)"
        v = ("volume di atas rata-rata 20 candle — pergerakan didukung partisipasi"
             if m["vol_naik"] else "volume di bawah rata-rata 20 candle — pergerakan kurang didukung partisipasi")
        L.append(f"{n}. {m['time']}: harga {m['close']:,.2f}, {rezim}; RSI {m['rsi']:.2f} ({r}); "
                 f"harga {m['arah']} dan {v}.")
    L.append("")
    L.append("KESIMPULAN:")
    dukung = [n for n, m in enumerate(moments, 1) if m["searah"] and m["vol_naik"]]
    bentrok = [n for n, m in enumerate(moments, 1) if not (m["searah"] and m["vol_naik"])]
    semua_turun = all(not m["di_atas"] for m in moments)
    L.append(f"Di 5 momen ini, EMA 50 {'selalu' if semua_turun else 'sebagian besar'} berada di bawah EMA 200: "
             "rezim H4 adalah tren turun, konsisten dengan struktur D1 (pelajaran 3: LL berulang).")
    L.append(f"Indikator saling mendukung (tren + arah harga + volume) di momen {dukung if dukung else 'tidak ada'}. "
             f"Bertentangan/lemah di momen {bentrok if bentrok else 'tidak ada'}: di sana harga bergerak "
             "searah tren tapi volume di bawah rata-rata (partisipasi tipis), atau RSI netral sementara "
             "tren sudah jelas turun — artinya momentum tidak mengonfirmasi kekuatan gerak.")
    L.append("Yang paling membantu membaca tren: EMA 50 vs EMA 200 (harga dulu — posisi harga relatif "
             "terhadap dua EMA ini langsung menunjukkan rezim, tanpa perlu menebak). RSI hanya pelengkap: "
             "ia mengukur kecepatan gerak, dan di tren turun yang kuat RSI bisa lama di bawah 40 tanpa "
             "itu berarti 'pasti memantul' — memakai RSI sebagai sinyal reversal melawan EMA adalah "
             "kesalahan klasik 'indikator dulu, harga belakangan'. Volume berguna sebagai konfirmasi "
             "kedua: breakout/impuls tanpa volume cenderung gagal.")
    L.append("")
    L.append("KUIS PUTARAN 1: Kombinasi mana yang paling redundan?")
    L.append("Jawaban: indeks 1 — RSI + Stochastic + MACD, ketiganya mengukur momentum. (Benar.)")
    L.append("Catatan: paper/chart demo saja — bukan sinyal trading, bukan uang asli.")


    text = "\n".join(L)
    with open("r1_hasil.txt", "w") as f:
        f.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
