"""Ambil data klines publik Binance (data-api.binance.vision, tanpa API key)
untuk dipakai bersama oleh semua pelajaran Trading Kripto 2026-11-21.
Sumber: endpoint publik, setara fetch_ohlcv() CCXT (CCXT tidak tersedia di VM ini).
"""
import json, os, time, urllib.request

BASE = "https://data-api.binance.vision/api/v3/klines"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(OUT, exist_ok=True)

JOBS = [
    ("BTCUSDT", "1h", 200), ("BTCUSDT", "4h", 200), ("BTCUSDT", "1d", 120),
    ("BTCUSDT", "1w", 40), ("BTCUSDT", "15m", 200), ("BTCUSDT", "5m", 200),
    ("ETHUSDT", "1h", 200), ("ETHUSDT", "4h", 200), ("ETHUSDT", "1d", 120),
    ("ETHUSDT", "15m", 200),
    ("SOLUSDT", "1h", 200), ("SOLUSDT", "4h", 200), ("SOLUSDT", "1d", 120),
    ("SOLUSDT", "15m", 200),
]

for symbol, interval, limit in JOBS:
    url = f"{BASE}?symbol={symbol}&interval={interval}&limit={limit}"
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                raw = json.load(r)
            break
        except Exception as e:
            print(f"RETRY {symbol} {interval}: {e}")
            time.sleep(2)
            raw = None
    if raw is None:
        print(f"GAGAL {symbol} {interval}")
        continue
    path = os.path.join(OUT, f"{symbol.lower()}_{interval}.json")
    with open(path, "w") as f:
        json.dump(raw, f)
    print(f"OK {symbol} {interval}: {len(raw)} candle -> {path}")
print("SELESAI")
