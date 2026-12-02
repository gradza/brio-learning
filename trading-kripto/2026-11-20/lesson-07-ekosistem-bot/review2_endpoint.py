#!/usr/bin/env python3
"""Putaran 2 L7 — variasi endpoint: statistik 24 jam + order book depth.

Putaran 1 memakai /ticker/price (harga terakhir). Putaran 2 memakai:
  - GET /api/v3/ticker/24hr  -> perubahan 24 jam, high/low, volume
  - GET /api/v3/depth        -> order book (bid/ask) 5 level teratas
untuk BTC/USDT dan ETH/USDT, via data-api.binance.vision (mirror resmi
data pasar Binance; api.binance.com mengembalikan HTTP 451 dari sini).
Data publik saja, tanpa API key, tanpa order.
"""
import json
import urllib.request

BASE = "https://data-api.binance.vision"


def get(path):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": "Brio-learning/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


for sym in ["BTCUSDT", "ETHUSDT"]:
    t = get(f"/api/v3/ticker/24hr?symbol={sym}")
    print(f"== {sym} (24 jam) ==")
    print(f"  lastPrice   : {t['lastPrice']}")
    print(f"  priceChange : {t['priceChange']} ({t['priceChangePercent']}%)")
    print(f"  highPrice   : {t['highPrice']} | lowPrice: {t['lowPrice']}")
    print(f"  volume      : {t['volume']} {sym[:3]} | quoteVolume: {t['quoteVolume']} USDT")
    print(f"  weightedAvg : {t['weightedAvgPrice']} | trades: {t['count']}")
    d = get(f"/api/v3/depth?symbol={sym}&limit=5")
    best_bid = float(d["bids"][0][0]); best_ask = float(d["asks"][0][0])
    spread = best_ask - best_bid
    print(f"  order book 5 level: best bid {best_bid} | best ask {best_ask} | "
          f"spread {spread:.2f} ({spread / best_bid * 100:.4f}%)")
    print(f"  total bid qty (5 lvl): {sum(float(b[1]) for b in d['bids']):.4f} | "
          f"total ask qty (5 lvl): {sum(float(a[1]) for a in d['asks']):.4f}")
