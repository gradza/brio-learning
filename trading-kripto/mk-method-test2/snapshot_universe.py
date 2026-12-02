#!/usr/bin/env python3
"""Snapshot universe top-200-USDT untuk Test #2 MK (fixed list).

Sumber: OKX /market/tickers (instType=SWAP), hanya -USDT-SWAP.
Volume USDT 24j = volCcyQuote24h bila ada, else volCcy24h x last
(field volCcyQuote24h TIDAK ADA di OKX per cek kajian 27 Nov 08:10 WIB,
jadi fallback perkalian yang dipakai — sama seperti evaluasi 26 Nov).
TANPA floor $5M — top-200 menggantikannya (kajian §2).

Output (seperti diperintahkan task implementasi):
  ~/workspace/brio-belajar/trading-kripto/mk-method-mtf/universe_test2_20261127.json
Isi: timestamp + sumber + daftar 200 simbol {symbol, instId, rank, vol_usdt_24h,
last, chg_pct_24h} + nilai batas rank 200 vs 201.
"""
import json
import os
import time
from datetime import datetime, timedelta, timezone

import requests

OKX_TICK_URL = "https://www.okx.com/api/v5/market/tickers?instType=SWAP"
OUT = os.path.expanduser(
    "~/workspace/brio-belajar/trading-kripto/mk-method-mtf/universe_test2_20261127.json")
WIB = timezone(timedelta(hours=7))
TOP_N = 200


def main():
    r = requests.get(OKX_TICK_URL, timeout=30)
    r.raise_for_status()
    data = r.json()
    if data.get("code") != "0":
        raise RuntimeError(f"OKX tickers error code={data.get('code')} msg={data.get('msg')}")
    rows = []
    for t in data.get("data", []):
        inst_id = t.get("instId", "")
        if not inst_id.endswith("-USDT-SWAP"):
            continue
        try:
            last = float(t["last"])
            open24 = float(t["open24h"])
            qv = t.get("volCcyQuote24h")
            if qv is not None:
                vol = float(qv)
                vol_src = "volCcyQuote24h"
            else:
                vol = float(t["volCcy24h"]) * last
                vol_src = "volCcy24h x last"
        except (KeyError, ValueError, TypeError):
            continue
        rows.append({
            "symbol": inst_id.split("-")[0],
            "instId": inst_id,
            "last": last,
            "vol_usdt_24h": vol,
            "vol_src": vol_src,
            "chg_pct_24h": (last - open24) / open24 * 100.0 if open24 > 0 else None,
        })
    rows.sort(key=lambda x: x["vol_usdt_24h"], reverse=True)
    top = rows[:TOP_N]
    for i, row in enumerate(top, start=1):
        row["rank"] = i
    boundary = {}
    if len(rows) > TOP_N:
        boundary = {"rank_200_vol_usdt": top[-1]["vol_usdt_24h"],
                    "rank_201_symbol": rows[TOP_N]["symbol"],
                    "rank_201_vol_usdt": rows[TOP_N]["vol_usdt_24h"]}
    snap = {
        "snapshot_time_wib": datetime.now(WIB).isoformat(),
        "snapshot_ts_ms": int(time.time() * 1000),
        "source": "OKX /market/tickers instType=SWAP, -USDT-SWAP only",
        "rule": "top-200 by vol_usdt_24h (volCcyQuote24h if present else volCcy24h x last); NO $5M floor (top-200 replaces it, kajian §2)",
        "total_usdt_swap_tickers": len(rows),
        "n": len(top),
        "boundary": boundary,
        "symbols": top,
    }
    with open(OUT, "w") as f:
        json.dump(snap, f, indent=1)
    print(f"[snapshot] {len(top)} symbols, total USDT-SWAP tickers {len(rows)}")
    print(f"[snapshot] rank 1: {top[0]['symbol']} ${top[0]['vol_usdt_24h']:,.0f}")
    print(f"[snapshot] rank 200: {top[-1]['symbol']} ${top[-1]['vol_usdt_24h']:,.0f}")
    if boundary:
        print(f"[snapshot] rank 201: {boundary['rank_201_symbol']} "
              f"${boundary['rank_201_vol_usdt']:,.0f}")
    print(f"[snapshot] wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
