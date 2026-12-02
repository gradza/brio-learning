#!/usr/bin/env python3
"""Trading Kripto — Pelajaran 1 (Anatomi Candle), PUTARAN 2 (review2).
Variasi BARU vs putaran 1: timeframe H4 (bukan D1), 12 candle H4 terakhir
BTC/USDT dari Binance (data-api.binance.vision). Plus sudut baru: klasifikasi
tipe candle dari rasio body/range (doji, marubozu-ish, hammer/shooting-star-ish).
"""
import json
from datetime import datetime, timezone

def load(path):
    with open(path) as f:
        return json.load(f)

def dt(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d %H:%M")

def classify(k):
    body_ratio = k["body"] / k["range"] if k["range"] else 0
    if body_ratio < 0.10:
        return "Doji (body <10% range — keraguan)"
    if body_ratio > 0.90:
        return "Marubozu-ish (body >90% range — tren kuat, wick minim)"
    if k["lower"] > 2 * k["body"] and k["upper"] < 0.5 * k["body"]:
        return "Hammer-ish (lower wick >2x body — potensi pantulan)"
    if k["upper"] > 2 * k["body"] and k["lower"] < 0.5 * k["body"]:
        return "Shooting-star-ish (upper wick >2x body — potensi tolak)"
    return "Candle normal"

def main():
    rows = load("../data_h4_100.json")[-12:]
    ks = []
    for r in rows:
        o, h, l, c = (float(r[1]), float(r[2]), float(r[3]), float(r[4]))
        ks.append({"date": dt(r[0]), "open": o, "high": h, "low": l, "close": c,
                   "body": abs(c - o), "upper": h - max(o, c),
                   "lower": min(o, c) - l, "range": h - l, "bull": c >= o})
    print("12 CANDLE H4 TERAKHIR BTC/USDT (Binance, data-api.binance.vision)")
    print(f"{'Waktu (UTC)':<17}{'Open':>10}{'High':>10}{'Low':>10}{'Close':>10}"
          f"{'Body':>9}{'UpWick':>9}{'LoWick':>9}{'Range':>9}")
    for k in ks:
        print(f"{k['date']:<17}{k['open']:>10.2f}{k['high']:>10.2f}{k['low']:>10.2f}"
              f"{k['close']:>10.2f}{k['body']:>9.2f}{k['upper']:>9.2f}{k['lower']:>9.2f}"
              f"{k['range']:>9.2f}")
    print()
    print(f"Body rata-rata H4 : {sum(k['body'] for k in ks)/len(ks):.2f}")
    print(f"Range rata-rata H4: {sum(k['range'] for k in ks)/len(ks):.2f}")
    print()
    by_body = sorted(ks, key=lambda k: k["body"], reverse=True)[:2]
    print("2 BODY TERPANJANG (H4):")
    for k in by_body:
        print(f"- {k['date']}: body ${k['body']:.2f} ({'Bullish' if k['bull'] else 'Bearish'}), "
              f"range ${k['range']:.2f} — pergerakan 4-jam yang sangat menentukan arah sesi itu.")
    by_wick = sorted(ks, key=lambda k: k["upper"] + k["lower"], reverse=True)[:2]
    print("2 WICK TERPANJANG (H4):")
    for k in by_wick:
        print(f"- {k['date']}: total wick ${k['upper']+k['lower']:.2f} "
              f"(atas ${k['upper']:.2f}, bawah ${k['lower']:.2f}) — harga sempat "
              f"menyapu jauh lalu kembali, likuiditas di kedua sisi tersapu.")
    print()
    print("KLASIFIKASI TIPE (sudut baru putaran 2):")
    for k in ks:
        print(f"- {k['date']}: {classify(k)}")
    print()
    # Kuis latihan dari data nyata: candle H4 body terpanjang
    top = by_body[0]
    print(f"KUIS LATIHAN (data nyata): candle H4 {top['date']} open "
          f"${top['open']:.2f}, close ${top['close']:.2f}, high ${top['high']:.2f}, "
          f"low ${top['low']:.2f} -> body ${top['body']:.2f}, "
          f"range ${top['range']:.2f}.")

if __name__ == "__main__":
    main()
