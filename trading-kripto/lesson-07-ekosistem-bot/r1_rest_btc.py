#!/usr/bin/env python3
"""Padanan REST publik untuk contoh CCXT pelajaran 7 putaran 1.

Kode yang diminta pelajaran:
    import ccxt; exchange = ccxt.binance()
    ticker = exchange.fetch_ticker('BTC/USDT'); print(ticker['last'])

Library CCXT TIDAK tersedia di environment ini (ImportError, lihat
r1_hasil.txt), jadi yang dijalankan adalah padanan langsungnya:
GET https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT
yaitu endpoint yang dipakai CCXT di balik fetch_ticker('BTC/USDT').

Catatan: api.binance.com mengembalikan HTTP 451 dari environment ini,
jadi dipakai dua mirror resmi data pasar Binance yang merespons 200:
data-api.binance.vision dan api.binance.us, plus cross-check Kraken.
Tidak ada API key, tidak ada order, hanya data publik (paper saja).
"""
import json
import urllib.request

URLS = [
    ("data-api.binance.vision",
     "https://data-api.binance.vision/api/v3/ticker/price?symbol=BTCUSDT"),
    ("api.binance.us",
     "https://api.binance.us/api/v3/ticker/price?symbol=BTCUSDT"),
    ("Kraken (cross-check)",
     "https://api.kraken.com/0/public/Ticker?pair=XBTUSDT"),
]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Brio-learning/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


if __name__ == "__main__":
    for name, url in URLS:
        try:
            body = get(url)
            if "price" in body:
                print(f"{name}: BTC/USDT last = {body['price']}")
            else:
                print(f"{name}: last trade = {body['result']['XBTUSDT']['c'][0]}")
        except Exception as e:
            print(f"{name}: GAGAL ({type(e).__name__}: {e})")
