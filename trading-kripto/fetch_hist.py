"""Fetch riwayat 1d BTC & ETH 2023-01-01 .. 2026-11-19 untuk Trading Kripto Hari-4.

ATURAN: data dibatasi sampai 19 Nov 2026 23:59:59 UTC.
Jendela crash 20-21 Nov 2026 adalah ANOMALI yang DIKECUALIKAN (keputusan
Melatix 2026-11-21) -- tidak dipakai sebagai bukti representatif.
Paginasi mundur dengan endTime karena limit Binance = 1000 candle/call.
"""
import json, os, time, urllib.request, urllib.parse, datetime

BASE = "https://data-api.binance.vision/api/v3/klines"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(OUT, exist_ok=True)

END_MS = int(datetime.datetime(2026, 11, 19, 23, 59, 59, tzinfo=datetime.timezone.utc).timestamp() * 1000)
START_MS = int(datetime.datetime(2023, 1, 1, tzinfo=datetime.timezone.utc).timestamp() * 1000)

def fetch_hist(symbol, interval="1d"):
    all_rows = []
    end = END_MS
    while True:
        q = urllib.parse.urlencode({"symbol": symbol, "interval": interval,
                                    "limit": 1000, "endTime": end})
        raw = None
        for attempt in range(3):
            try:
                with urllib.request.urlopen(BASE + "?" + q, timeout=30) as r:
                    raw = json.load(r)
                break
            except Exception as e:
                print(f"RETRY {symbol} end={end}: {e}")
                time.sleep(2)
        if not raw:
            print(f"GAGAL {symbol} end={end}")
            break
        all_rows = raw + all_rows
        first_ms = raw[0][0]
        print(f"  chunk {symbol}: {len(raw)} candle, {datetime.datetime.fromtimestamp(first_ms/1000, datetime.timezone.utc).date()}..")
        if first_ms <= START_MS or len(raw) < 1000:
            break
        end = first_ms - 1
        time.sleep(0.3)
    all_rows = [c for c in all_rows if START_MS <= c[0] <= END_MS]
    # dedup by open time
    seen = {}
    for c in all_rows:
        seen[c[0]] = c
    rows = [seen[k] for k in sorted(seen)]
    path = os.path.join(OUT, f"{symbol.lower()}_{interval}_hist.json")
    with open(path, "w") as f:
        json.dump(rows, f)
    print(f"OK {symbol} {interval}: {len(rows)} candle "
          f"{datetime.datetime.fromtimestamp(rows[0][0]/1000, datetime.timezone.utc).date()}.."
          f"{datetime.datetime.fromtimestamp(rows[-1][0]/1000, datetime.timezone.utc).date()} -> {path}")

for sym in ["BTCUSDT", "ETHUSDT", "SOLUSDT"]:
    fetch_hist(sym)
print("SELESAI")
