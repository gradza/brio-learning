#!/usr/bin/env python3
"""Download genuine Binance USDT-perp klines from data.binance.vision
(monthly zips). No API key, no trading — public archive only.

Universe: 15 symbols x intervals 1d/4h/1h/15m x Jan 2024 - Oct 2025.
Verifies each zip: opens, contains one CSV, row count > 0, sample close
price sane (> 0). Missing archives are recorded in download_report.json
(never silently skipped).
"""
import json
import os
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

WORKDIR = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(WORKDIR, "data", "klines")
BASE = "https://data.binance.vision/data/futures/um/monthly/klines"

SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "DOGEUSDT",
           "ADAUSDT", "LINKUSDT", "AVAXUSDT", "LTCUSDT", "DOTUSDT",
           "NEARUSDT", "ATOMUSDT", "UNIUSDT", "ARBUSDT", "OPUSDT"]
INTERVALS = ["1d", "4h", "1h", "15m"]
PERIODS = [(y, m) for y in (2024, 2025) for m in range(1, 13)
           if not (y == 2025 and m > 10)]


def fetch_one(job):
    sym, iv, y, m = job
    name = f"{sym}-{iv}-{y}-{m:02d}"
    path = os.path.join(DATA, f"{name}.zip")
    url = f"{BASE}/{sym}/{iv}/{name}.zip"
    if os.path.exists(path):
        # verify existing file still opens
        try:
            with zipfile.ZipFile(path) as z:
                inner = z.namelist()[0]
                n = sum(1 for _ in z.open(inner))
            return {"job": name, "status": "cached", "rows": n}
        except Exception as e:  # noqa: BLE001
            os.remove(path)
    for attempt in range(3):
        try:
            r = requests.get(url, timeout=60)
            if r.status_code == 404:
                return {"job": name, "status": "missing_404", "rows": 0}
            r.raise_for_status()
            with open(path, "wb") as f:
                f.write(r.content)
            with zipfile.ZipFile(path) as z:
                inner = z.namelist()[0]
                rows = z.read(inner).decode().strip().splitlines()
            if len(rows) < 5:
                return {"job": name, "status": "too_few_rows",
                        "rows": len(rows)}
            sample = rows[len(rows) // 2].split(",")
            close = float(sample[4])
            if close <= 0:
                return {"job": name, "status": "bad_price", "rows": len(rows)}
            return {"job": name, "status": "ok", "rows": len(rows),
                    "sample_close": close}
        except Exception as e:  # noqa: BLE001
            last = e
    return {"job": name, "status": f"error: {last}", "rows": 0}


def main():
    os.makedirs(DATA, exist_ok=True)
    jobs = [(s, iv, y, m) for s in SYMBOLS for iv in INTERVALS for (y, m) in PERIODS]
    print(f"[download] {len(jobs)} files to fetch/verify")
    results = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(fetch_one, j): j for j in jobs}
        done = 0
        for fut in as_completed(futs):
            results.append(fut.result())
            done += 1
            if done % 200 == 0:
                print(f"[download] {done}/{len(jobs)} done")
    by_status = {}
    for r in results:
        by_status.setdefault(r["status"] if not r["status"].startswith("error") else "error", []).append(r["job"])
    missing = [r for r in results if r["status"] not in ("ok", "cached")]
    total_mb = sum(os.path.getsize(os.path.join(DATA, f"{r['job']}.zip"))
                   for r in results if r["status"] in ("ok", "cached")
                   and os.path.exists(os.path.join(DATA, f"{r['job']}.zip"))) / 1e6
    print(f"[download] ok/cached: {len(results) - len(missing)}, problems: {len(missing)}, size: {total_mb:.1f} MB")
    for r in missing:
        print(f"  PROBLEM {r['job']}: {r['status']}")
    with open(os.path.join(WORKDIR, "data", "download_report.json"), "w") as f:
        json.dump({"total_jobs": len(results), "size_mb": round(total_mb, 1),
                   "by_status": {k: len(v) for k, v in by_status.items()},
                   "problems": missing, "results": results}, f, indent=1)
    return 0 if not missing else 1


if __name__ == "__main__":
    raise SystemExit(main())
