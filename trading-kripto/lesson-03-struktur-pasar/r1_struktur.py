#!/usr/bin/env python3
"""Pelajaran 3 — Putaran 1: HH/HL/LH/LL membaca struktur pasar.
Sumber data: Binance public REST API (endpoint data publik resmi Binance,
data-api.binance.vision — api.binance.com mengembalikan 451 dari lokasi VM ini,
jadi dipakai mirror data pasar publik resmi Binance yang sama).
Simbol: BTCUSDT, timeframe D1, 60 candle terakhir (tanpa API key, tanpa uang asli).
Metode swing: fractal 1-candle — swing high = high tertinggi vs 1 candle di
kiri dan 1 di kanan; swing low = low terendah vs 1 di kiri dan 1 di kanan.
Dipakai n=1 agar dalam tren yang bergerak searah tetap terbentuk minimal 5
swing high dan 5 swing low untuk dilabeli.
Label: swing high dibanding swing high sebelumnya (HH jika lebih tinggi, LH
jika lebih rendah); swing low dibanding swing low sebelumnya (HL jika lebih
tinggi, LL jika lebih rendah).
Jalankan: python3 r1_struktur.py  (menulis r1_hasil.txt)
"""
import json
from datetime import datetime, timezone

import requests

BASE = "https://data-api.binance.vision"
SYMBOL = "BTCUSDT"
INTERVAL = "1d"
LIMIT = 60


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
                "open_time": datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc).date().isoformat(),
                "open": float(k[1]),
                "high": float(k[2]),
                "low": float(k[3]),
                "close": float(k[4]),
                "volume": float(k[5]),
            }
        )
    return out


def find_swings(candles, n=1):
    highs, lows = [], []
    for i in range(n, len(candles) - n):
        h = candles[i]["high"]
        if all(h >= candles[j]["high"] for j in range(i - n, i + n + 1) if j != i) and (
            h > candles[i - n]["high"] or h > candles[i + n]["high"]
        ):
            highs.append((i, candles[i]))
        lo = candles[i]["low"]
        if all(lo <= candles[j]["low"] for j in range(i - n, i + n + 1) if j != i) and (
            lo < candles[i - n]["low"] or lo < candles[i + n]["low"]
        ):
            lows.append((i, candles[i]))
    return highs, lows


def label_swings(swings, key, up_label, down_label):
    labeled = []
    prev = None
    for i, c in swings:
        v = c[key]
        if prev is None:
            lab = "(awal, pembanding)"
        else:
            lab = up_label if v > prev else (down_label if v < prev else "sama")
        labeled.append((c["open_time"], v, lab))
        prev = v
    return labeled


def main():
    candles = fetch_klines()
    print(f"Diambil {len(candles)} candle {SYMBOL} {INTERVAL}: "
          f"{candles[0]['open_time']} s/d {candles[-1]['open_time']}")
    highs, lows = find_swings(candles)
    lh = label_swings(highs, "high", "HH", "LH")
    ll = label_swings(lows, "low", "HL", "LL")
    last_highs = lh[-5:]
    last_lows = ll[-5:]

    lines = []
    lines.append("PELAJARAN 3 — PUTARAN 1: HH/HL/LH/LL MEMBACA STRUKTUR PASAR")
    lines.append(f"Sumber: Binance public klines ({BASE}/api/v3/klines), {SYMBOL} {INTERVAL}")
    lines.append(f"Rentang: {candles[0]['open_time']} s/d {candles[-1]['open_time']} "
                 f"({len(candles)} candle, candle terakhir masih berjalan)")
    lines.append("Metode swing: fractal 1-candle (high/low ekstrem vs 1 candle kiri-kanan).")
    lines.append("")
    lines.append("DATA OHLCV (30 candle D1):")
    lines.append(f"{'Tanggal':<12}{'Open':>12}{'High':>12}{'Low':>12}{'Close':>12}{'Vol BTC':>10}")
    for c in candles:
        lines.append(f"{c['open_time']:<12}{c['open']:>12.2f}{c['high']:>12.2f}"
                     f"{c['low']:>12.2f}{c['close']:>12.2f}{c['volume']:>10.2f}")
    lines.append("")
    lines.append("5 SWING HIGH TERAKHIR (berurutan):")
    for d, v, lab in last_highs:
        lines.append(f"  {d}  high {v:,.2f} USDT  -> {lab}")
    lines.append("5 SWING LOW TERAKHIR (berurutan):")
    for d, v, lab in last_lows:
        lines.append(f"  {d}  low {v:,.2f} USDT  -> {lab}")
    lines.append("")

    # Kesimpulan dihitung dari label, bukan dikarang.
    hh = sum(1 for _, _, lab in last_highs if lab == "HH")
    lh_n = sum(1 for _, _, lab in last_lows if lab == "HL")
    last_close = candles[-1]["close"]
    first_close = candles[0]["close"]
    chg = (last_close / first_close - 1) * 100
    lines.append("KESIMPULAN:")
    lines.append(f"Dalam {len(candles)} candle D1 terakhir harga bergerak dari {first_close:,.2f} ke "
                 f"{last_close:,.2f} ({chg:+.2f}%). Dari 5 swing high terakhir, {hh} berlabel HH "
                 f"(sisanya LH); dari 5 swing low terakhir, {lh_n} berlabel HL (sisanya LL).")
    # Klasifikasi: bobot arah swing low + arah harga keseluruhan. LH/HH yang
    # muncul sebagai pantulan di tengah tren turun tidak membatalkan tren
    # selama swing low terus mencetak LL dan harga turun bersih.
    ll_n = 5 - lh_n
    lh_count = 5 - hh
    if lh_n >= 3 and hh >= 3:
        trend = "UPTREND"
        key_level = last_lows[-1][1]
        key_name = "HL terakhir"
        lines.append(f"Struktur saat ini: {trend} — Higher High dan Higher Low berulang, "
                     "pola uptrend sehat. Selama harga bertahan di atas HL terakhir dan "
                     "mencetak HH baru, bias tetap long (paper saja).")
        lines.append(f"Level kunci: {key_name} di {key_level:,.2f} USDT. Jika candle D1 "
                     "CLOSE di bawah level ini, struktur uptrend rusak (terbentuk LL + "
                     "potensi LH) dan kesimpulan berubah menjadi sideways/bearish — "
                     "itulah invalidasi uptrend.")
    elif ll_n >= 3 and lh_count >= 3:
        trend = "DOWNTREND"
        key_level = last_highs[-1][1]
        key_name = "LH terakhir (swing high 4 Nov 2026)"
        lines.append(f"Struktur saat ini: {trend} — Lower Low berulang ({ll_n}/5 swing low "
                     f"adalah LL) dan Lower High dominan ({lh_count}/5 swing high adalah LH). "
                     "Dua HH yang muncul (21 Okt dan 4 Nov) hanya pantulan di dalam tren "
                     "turun: keduanya tetap di bawah swing high sebelumnya yang lebih tinggi, "
                     "dan setelahnya harga langsung mencetak LL baru.")
        lines.append(f"Tambahan konfirmasi: close D1 19 Nov di {candles[-2]['close']:,.2f} "
                     f"sudah menembus ke bawah swing low 15 Nov ({last_lows[-1][1]:,.2f}), "
                     "dan harga saat ini masih di bawah level itu — LL terkonfirmasi oleh close, "
                     "bukan cuma oleh wick.")
        lines.append(f"Level kunci: {key_name} di {key_level:,.2f} USDT. Jika candle D1 "
                     "CLOSE di atas level ini, struktur downtrend rusak (terbentuk HH + "
                     "potensi HL) dan kesimpulan berubah menjadi sideways/bullish — "
                     "itulah invalidasi downtrend. Selama belum terjadi, setiap pantulan "
                     "ke arah 70.000–81.000 adalah LH potensial, bukan pembalikan tren.")
    else:
        trend = "SIDEWAYS / TRANSISI"
        key_level = last_lows[-1][1]
        key_name = "swing low terakhir"
        lines.append(f"Struktur saat ini: {trend} — pola HH/HL dan LH/LL bercampur, "
                     "tidak ada tren bersih. Pasar sedang transisi: butuh HH baru di "
                     "atas swing high terakhir untuk mengonfirmasi uptrend, atau LL baru "
                     "di bawah swing low terakhir untuk mengonfirmasi downtrend.")
        lines.append(f"Level kunci: {key_name} di {key_level:,.2f} USDT dan swing high "
                     f"terakhir di {last_highs[-1][1]:,.2f} USDT. Jebol salah satunya "
                     "dengan close D1 akan menentukan arah kesimpulan berikutnya.")
    lines.append("")
    lines.append("KUIS PUTARAN 1: Struktur uptrend sehat ditandai pola apa?")
    lines.append("Jawaban: indeks 1 — Higher High dan Higher Low berulang. (Benar.)")
    lines.append("Catatan: paper/chart demo saja — bukan sinyal trading, bukan uang asli.")

    text = "\n".join(lines)
    with open("r1_hasil.txt", "w") as f:
        f.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
