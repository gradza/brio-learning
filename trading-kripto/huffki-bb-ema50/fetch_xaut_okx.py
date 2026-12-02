#!/usr/bin/env python3
"""Ambil klines 30m XAUT-USDT (spot) dari OKX public API (history-candles).

Alasan: Binance TIDAK punya histori XAUTUSDT untuk 2024-2025 —
data.binance.vision 404 untuk semua interval, dan klines API
(data-api.binance.vision) mengembalikan candle pertama 2026-03-26
(pair baru (re)listing di host itu). OKX spot XAUT-USDT listing sejak
Jul 2022 dan punya histori penuh. Sumber ini BERBEDA dari 15 simbol
lain (Binance spot zips) — dicatat eksplisit di REPORT.md.

OKX history-candles: max 100 candle/call, paginasi mundur dengan `after`
(ts ms, eksklusif — PERILAKU TERUKUR 28 Nov 2026: `after`=X mengembalikan
100 candle terbaru dengan ts < X; param `before` DIABAIKAN server dan
selalu mengembalikan 100 candle terbaru — JANGAN pakai `before`).
Stdlib only, public endpoint, tanpa API key.
"""
import csv
import json
import os
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "XAUT-USDT-30m.csv")
START_MS = 1701388800000   # 2023-12-01T00:00:00Z (warmup)
END_MS = 1761955200000     # 2025-11-01T00:00:00Z (akhir jendela)
URL = ("https://www.okx.com/api/v5/market/history-candles"
       "?instId=XAUT-USDT&bar=30m&limit=100&after={after}")


def fetch_page(after):
    req = urllib.request.Request(
        URL.format(after=after),
        headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) "
                               "AppleWebKit/537.36 (KHTML, like Gecko) "
                               "Chrome/120.0 Safari/537.36",
                 "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r)
    if d.get("code") != "0":
        raise RuntimeError(f"OKX error: {d}")
    return d["data"]


def main():
    rows = []
    after = END_MS
    calls = 0
    while True:
        data = fetch_page(after)
        calls += 1
        if not data:
            break
        # OKX mengembalikan terbaru-dulu; tiap bar: [ts,o,h,l,c,vol,volCcy,volCcyQuote,confirm]
        for b in data:
            ts = int(b[0])
            if ts < START_MS:
                continue
            rows.append((ts, float(b[1]), float(b[2]), float(b[3]),
                         float(b[4]), float(b[5])))
        oldest = int(data[-1][0])
        print(f"call {calls}: {len(data)} bars, tertua "
              f"{time.strftime('%Y-%m-%d', time.gmtime(oldest/1000))}, "
              f"total {len(rows)}", flush=True)
        if oldest <= START_MS:
            break
        after = oldest
        time.sleep(0.15)
    rows.sort()
    # dedup + cek kontinuitas 30m
    out, seen = [], set()
    for r in rows:
        if r[0] not in seen:
            seen.add(r[0])
            out.append(r)
    gaps = sum(1 for a, b in zip(out, out[1:]) if b[0] - a[0] != 1800000)
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ts", "o", "h", "l", "c", "v"])
        w.writerows(out)
    print(f"SELESAI: {len(out)} candle, {calls} calls, gap_30m={gaps}, "
          f"rentang {time.strftime('%Y-%m-%d', time.gmtime(out[0][0]/1000))} "
          f".. {time.strftime('%Y-%m-%d', time.gmtime(out[-1][0]/1000))}")
    print(f"file: {OUT}")


if __name__ == "__main__":
    main()
