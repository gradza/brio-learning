#!/usr/bin/env python3
"""Trading Kripto — Pelajaran 1 (Anatomi Candle), PUTARAN 3 (review3).
Variasi BARU vs putaran 1 & 2: jendela tanggal BERBEDA — 10 candle D1
dari 11–20 hari lalu (2026-11-01 s.d. 2026-11-10), saat BTC masih di
$73.000–$82.000 (sebelum kejatuhan 11–14 Nov). Sudut baru: rasio
body/range per candle + perbandingan volatilitas (range rata-rata)
dengan putaran 1.
"""
import json
from datetime import datetime, timezone

def load(path):
    with open(path) as f:
        return json.load(f)

def dt(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%d")

def main():
    rows = load("../data_d1_60.json")[-20:-10]
    ks = []
    for r in rows:
        o, h, l, c = (float(r[1]), float(r[2]), float(r[3]), float(r[4]))
        ks.append({"date": dt(r[0]), "open": o, "high": h, "low": l, "close": c,
                   "body": abs(c - o), "upper": h - max(o, c),
                   "lower": min(o, c) - l, "range": h - l, "bull": c >= o})
    print("10 CANDLE D1, 11–20 HARI LALU (2026-11-01 s.d. 2026-11-10) — BTC/USDT")
    print(f"{'Tanggal':<12}{'Open':>10}{'High':>10}{'Low':>10}{'Close':>10}"
          f"{'Body':>9}{'UpWick':>9}{'LoWick':>9}{'Range':>9}{'Body/Range':>11}  Arah")
    for k in ks:
        print(f"{k['date']:<12}{k['open']:>10.2f}{k['high']:>10.2f}{k['low']:>10.2f}"
              f"{k['close']:>10.2f}{k['body']:>9.2f}{k['upper']:>9.2f}{k['lower']:>9.2f}"
              f"{k['range']:>9.2f}{k['body']/k['range']:>10.2f}  "
              f"{'Bullish' if k['bull'] else 'Bearish'}")
    print()
    avg_body = sum(k["body"] for k in ks) / len(ks)
    avg_range = sum(k["range"] for k in ks) / len(ks)
    print(f"Body rata-rata : {avg_body:.2f}  (putaran 1: 1515.77)")
    print(f"Range rata-rata: {avg_range:.2f}  (putaran 1: 2880.82)")
    print(f"Kesimpulan: pada 1–10 Nov volatilitas (range) {avg_range/2880.82*100:.0f}% dari 11–20 Nov — "
          f"hanya sedikit lebih tenang; dua candle terbesar justru ada di "
          f"jendela ini (4–5 Nov, range $5.459 & $5.709).")
    print()
    by_body = sorted(ks, key=lambda k: k["body"], reverse=True)[:2]
    print("2 BODY TERPANJANG (jendela ini):")
    for k in by_body:
        print(f"- {k['date']}: body ${k['body']:.2f} ({'Bullish' if k['bull'] else 'Bearish'}), "
              f"range ${k['range']:.2f} — candle penentu arah pada masanya.")
    by_wick = sorted(ks, key=lambda k: k["upper"] + k["lower"], reverse=True)[:2]
    print("2 WICK TERPANJANG (jendela ini):")
    for k in by_wick:
        print(f"- {k['date']}: total wick ${k['upper']+k['lower']:.2f} "
              f"(atas ${k['upper']:.2f}, bawah ${k['lower']:.2f}), body ${k['body']:.2f} — "
              f"harga sempat menyapu jauh ke satu/banyak arah lalu kembali.")
    print()
    doji = [k for k in ks if k["body"] / k["range"] < 0.10]
    print(f"Candle doji-ish (body <10% range): {len(doji)} — "
          + (", ".join(k["date"] for k in doji) if doji else "tidak ada"))
    print()
    top = by_body[0]
    print(f"KUIS LATIHAN (data nyata): candle D1 {top['date']} open "
          f"${top['open']:.2f}, close ${top['close']:.2f}, high ${top['high']:.2f}, "
          f"low ${top['low']:.2f} -> body ${top['body']:.2f}, "
          f"range ${top['range']:.2f}.")

if __name__ == "__main__":
    main()
