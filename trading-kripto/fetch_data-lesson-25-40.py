"""Ambil data klines publik Binance (data-api.binance.vision, tanpa API key)
untuk Trading Kripto Hari-3 (2026-11-22).

ATURAN: data dibatasi sampai 19 Nov 2026 23:59:59 UTC (endTime).
Jendela crash 20-21 Nov 2026 adalah ANOMALI yang DIKECUALIKAN dari pembelajaran
(keputusan Melatix 2026-11-21) -- tidak boleh dipakai sebagai bukti representatif.
"""
import json, os, time, urllib.request, urllib.parse

BASE = "https://data-api.binance.vision/api/v3/klines"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(OUT, exist_ok=True)

import datetime
END_MS = int(datetime.datetime(2026, 11, 19, 23, 59, 59, tzinfo=datetime.timezone.utc).timestamp() * 1000)
print("endTime =", datetime.datetime.fromtimestamp(END_MS / 1000, datetime.timezone.utc).isoformat())

JOBS = [
    ("BTCUSDT", "1d", 200), ("BTCUSDT", "4h", 300), ("BTCUSDT", "1h", 300),
    ("BTCUSDT", "15m", 300), ("BTCUSDT", "5m", 300), ("BTCUSDT", "1w", 60),
    ("ETHUSDT", "1d", 200), ("ETHUSDT", "4h", 300), ("ETHUSDT", "1h", 300),
    ("ETHUSDT", "15m", 300), ("ETHUSDT", "1w", 60),
    ("SOLUSDT", "1d", 200), ("SOLUSDT", "4h", 300), ("SOLUSDT", "1h", 300),
]

for symbol, interval, limit in JOBS:
    q = urllib.parse.urlencode({"symbol": symbol, "interval": interval,
                                "limit": limit, "endTime": END_MS})
    url = f"{BASE}?{q}"
    raw = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                raw = json.load(r)
            break
        except Exception as e:
            print(f"RETRY {symbol} {interval}: {e}")
            time.sleep(2)
    if raw is None:
        print(f"GAGAL {symbol} {interval}")
        continue
    path = os.path.join(OUT, f"{symbol.lower()}_{interval}.json")
    with open(path, "w") as f:
        json.dump(raw, f)
    last = datetime.datetime.fromtimestamp(raw[-1][0] / 1000, datetime.timezone.utc)
    first = datetime.datetime.fromtimestamp(raw[0][0] / 1000, datetime.timezone.utc)
    print(f"OK {symbol} {interval}: {len(raw)} candle {first.date()}..{last.date()} -> {path}")
print("SELESAI")
