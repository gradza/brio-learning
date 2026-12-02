#!/usr/bin/env python3
"""Trading Kripto — Pelajaran 1 (Anatomi Candle), Putaran 1.
Data NYATA: klines BTC/USDT dari Binance public market-data mirror
https://data-api.binance.vision/api/v3/klines (endpoint publik yang sama
dengan api.binance.com; api.binance.com diblokir geo dari VM ini dengan
pesan "Service unavailable from a restricted location", diverifikasi
2026-11-20). Tanpa API key, tanpa uang asli — paper/demo saja.
Mengambil 10 candle D1 terakhir, menghitung body / upper wick / lower
wick / range, menandai 2 body terpanjang & 2 wick terpanjang.
"""
import json
from datetime import datetime, timezone

SRC = "../data_d1_60.json"

def load(path):
    with open(path) as f:
        return json.load(f)

def analyse(rows):
    out = []
    for r in rows:
        o, h, l, c = (float(r[1]), float(r[2]), float(r[3]), float(r[4]))
        body = abs(c - o)
        upper = h - max(o, c)
        lower = min(o, c) - l
        rng = h - l
        out.append({
            "date": datetime.fromtimestamp(r[0] / 1000, timezone.utc).strftime("%Y-%m-%d"),
            "open": o, "high": h, "low": l, "close": c,
            "body": body, "upper": upper, "lower": lower, "range": rng,
            "bull": c >= o,
        })
    return out

def main():
    rows = load(SRC)[-10:]
    candles = analyse(rows)
    print("10 CANDLE D1 TERAKHIR BTC/USDT (Binance, data-api.binance.vision)")
    print(f"{'Tanggal':<12}{'Open':>10}{'High':>10}{'Low':>10}{'Close':>10}"
          f"{'Body':>9}{'UpWick':>9}{'LoWick':>9}{'Range':>9}  Arah")
    for k in candles:
        print(f"{k['date']:<12}{k['open']:>10.2f}{k['high']:>10.2f}{k['low']:>10.2f}"
              f"{k['close']:>10.2f}{k['body']:>9.2f}{k['upper']:>9.2f}{k['lower']:>9.2f}"
              f"{k['range']:>9.2f}  {'Bullish' if k['bull'] else 'Bearish'}")
    print()
    print(f"Body rata-rata : {sum(k['body'] for k in candles)/len(candles):.2f}")
    print(f"Range rata-rata: {sum(k['range'] for k in candles)/len(candles):.2f}")
    print(f"Wick atas rata-rata : {sum(k['upper'] for k in candles)/len(candles):.2f}")
    print(f"Wick bawah rata-rata: {sum(k['lower'] for k in candles)/len(candles):.2f}")
    print()
    by_body = sorted(candles, key=lambda k: k["body"], reverse=True)[:2]
    print("2 CANDLE BODY TERPANJANG:")
    for k in by_body:
        print(f"- {k['date']}: body ${k['body']:.2f} ({'Bullish' if k['bull'] else 'Bearish'}), "
              f"range ${k['range']:.2f} — "
              f"{'dorongan beli/penjual sangat kuat seharian, harga bergerak jauh dari open ke close.' if k['bull'] else 'tekanan jual sangat kuat seharian, harga ditutup jauh di bawah open.'}")
    by_wick = sorted(candles, key=lambda k: k["upper"] + k["lower"], reverse=True)[:2]
    print("2 CANDLE WICK TERPANJANG (upper+lower):")
    for k in by_wick:
        print(f"- {k['date']}: total wick ${k['upper']+k['lower']:.2f} "
              f"(atas ${k['upper']:.2f}, bawah ${k['lower']:.2f}), body ${k['body']:.2f} — "
              f"{'harga sempat didorong jauh ke dua arah lalu kembali, tanda keraguan / perebutan sengit antara buyer dan seller.'}")
    print()
    print("KUIS PUTARAN 1 (verifikasi hitung): open $67.000, close $68.000, "
          "high $68.500, low $66.200 -> body = |68000-67000| = $1.000; "
          "range = 68500-66200 = $2.300. Jawaban benar indeks 1.")

if __name__ == "__main__":
    main()
