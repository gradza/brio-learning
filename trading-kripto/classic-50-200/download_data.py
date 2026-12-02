#!/usr/bin/env python3
"""Download Binance UM monthly 1d klines Jun 2023 - Oct 2025 for 15 symbols.
Source: https://data.binance.vision/data/futures/um/monthly/klines/<SYM>USDT/1d/
Binance klines are UTC-aligned (open 00:00 UTC) by construction.
"""
import io, os, time, zipfile, json
import requests

WORKDIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(WORKDIR, "data", "klines")
SYMBOLS = ["BTC","ETH","SOL","XRP","DOGE","ADA","LINK","AVAX","LTC","DOT","NEAR","ATOM","UNI","ARB","OP"]
MONTHS = []
for y in (2023, 2024, 2025):
    for m in range(1, 13):
        if (y == 2023 and m < 6) or (y == 2025 and m > 10):
            continue
        MONTHS.append(f"{y}-{m:02d}")

def fetch(url, retries=3):
    last = None
    for _ in range(retries):
        try:
            r = requests.get(url, timeout=30)
            if r.status_code == 200:
                return r.content
            last = f"HTTP {r.status_code}"
        except Exception as e:
            last = str(e)
        time.sleep(1)
    raise RuntimeError(f"GET {url} failed: {last}")

total = 0
for sym in SYMBOLS:
    rows = []
    for mo in MONTHS:
        path = os.path.join(OUT, f"{sym}USDT-1d-{mo}.zip")
        if not os.path.exists(path):
            url = f"https://data.binance.vision/data/futures/um/monthly/klines/{sym}USDT/1d/{sym}USDT-1d-{mo}.zip"
            content = fetch(url)
            with open(path, "wb") as f:
                f.write(content)
            time.sleep(0.05)
        with zipfile.ZipFile(path) as z:
            name = z.namelist()[0]
            text = z.read(name).decode()
        lines = text.strip().split("\n")
        for ln in lines[1:]:  # skip header
            p = ln.split(",")
            rows.append({"ts": int(p[0]), "o": float(p[1]), "h": float(p[2]),
                         "l": float(p[3]), "c": float(p[4]), "v": float(p[5])})
    rows.sort(key=lambda r: r["ts"])
    # dedup + alignment check
    seen = set(); clean = []
    for r in rows:
        if r["ts"] in seen: continue
        seen.add(r["ts"]); clean.append(r)
    bad = [r["ts"] for r in clean if r["ts"] % 86400000 != 0]
    assert not bad, f"{sym}: {len(bad)} misaligned candles"
    out = os.path.join(WORKDIR, "data", f"{sym}.json")
    with open(out, "w") as f:
        json.dump(clean, f)
    total += len(clean)
    print(f"{sym}: {len(clean)} daily candles "
          f"{time.strftime('%Y-%m-%d', time.gmtime(clean[0]['ts']/1000))} .. "
          f"{time.strftime('%Y-%m-%d', time.gmtime(clean[-1]['ts']/1000))}")
print(f"TOTAL candles: {total}")
