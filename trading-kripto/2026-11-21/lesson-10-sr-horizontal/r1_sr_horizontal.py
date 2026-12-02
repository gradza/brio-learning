#!/usr/bin/env python3
"""
L10 R1 — S/R Horizontal dari Swing High dan Swing Low (ETH/USDT H4, paper)
Data: data/ethusdt_4h.json (200 candle Binance H4, klines publik).
Metode:
- Swing high: high[i] adalah max dari high[i-2..i+2] (fractal 2).
- Swing low: low[i] adalah min dari low[i-2..i+2].
- Ambil 3 swing high dan 3 swing low TERAKHIR.
- Zona = harga swing +/- 0,35% (zona realistis, bukan garis tipis).
- Uji zona: candle yang high/low masuk ke zona (hitung per zona, dari candle
  setelah swing terbentuk sampai candle terakhir).
- Penembusan: wick saja = high/low menembus zona tapi close kembali ke dalam/
  di sisi semula; penutupan = close menembus batas luar zona.
- Invalidasi: penutupan candle di luar zona (close di atas resistance / di
  bawah support) setelah zona terbentuk.
"""
import json
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21"
with open(f"{BASE}/data/ethusdt_4h.json") as f:
    raw = json.load(f)

candles = []
for k in raw:
    candles.append({
        "t": datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc),
        "o": float(k[1]), "h": float(k[2]), "l": float(k[3]), "c": float(k[4]),
        "v": float(k[5]),
    })
N = len(candles)
print(f"Data: ETH/USDT H4, {N} candle, {candles[0]['t']} s/d {candles[-1]['t']}")
print(f"Harga terakhir: {candles[-1]['c']:.2f} USDT\n")

W = 2  # fractal window
swing_highs, swing_lows = [], []
for i in range(W, N - W):
    hs = [candles[j]["h"] for j in range(i - W, i + W + 1)]
    ls = [candles[j]["l"] for j in range(i - W, i + W + 1)]
    if candles[i]["h"] == max(hs) and candles[i]["h"] > candles[i - 1]["h"] and candles[i]["h"] >= candles[i + 1]["h"]:
        swing_highs.append(i)
    if candles[i]["l"] == min(ls) and candles[i]["l"] < candles[i - 1]["l"] and candles[i]["l"] <= candles[i + 1]["l"]:
        swing_lows.append(i)

last_sh = swing_highs[-3:]
last_sl = swing_lows[-3:]
print("=== 3 SWING HIGH TERAKHIR (Resistance) ===")
for i in last_sh:
    c = candles[i]
    print(f"  idx {i} | {c['t'].strftime('%Y-%m-%d %H:%M')} UTC | high {c['h']:.2f} | close {c['c']:.2f}")
print("=== 3 SWING LOW TERAKHIR (Support) ===")
for i in last_sl:
    c = candles[i]
    print(f"  idx {i} | {c['t'].strftime('%Y-%m-%d %H:%M')} UTC | low {c['l']:.2f} | close {c['c']:.2f}")

ZONE = 0.0035  # +/- 0,35%

def analyse_zone(kind, idx, price):
    lo, hi = price * (1 - ZONE), price * (1 + ZONE)
    tests = 0
    wick_only_breaks = 0
    close_breaks = []
    for j in range(idx + 1, N):
        c = candles[j]
        touched = False
        if kind == "R":  # resistance: harga mendekat dari bawah
            if c["h"] >= lo:
                touched = True
            if c["h"] > hi and c["c"] <= hi:
                wick_only_breaks += 1
            if c["c"] > hi:
                close_breaks.append((j, c))
        else:  # support: harga mendekat dari atas
            if c["l"] <= hi:
                touched = True
            if c["l"] < lo and c["c"] >= lo:
                wick_only_breaks += 1
            if c["c"] < lo:
                close_breaks.append((j, c))
        if touched:
            tests += 1
    return lo, hi, tests, wick_only_breaks, close_breaks

print(f"\n=== ZONA (+/- {ZONE*100:.2f}%) DAN PENGUJIAN ===")
for i in last_sh:
    p = candles[i]["h"]
    lo, hi, tests, wick, close_br = analyse_zone("R", i, p)
    print(f"RESISTANCE dari swing high idx {i} ({candles[i]['t'].strftime('%Y-%m-%d')}): zona {lo:.2f} - {hi:.2f}")
    print(f"  Diuji {tests} kali setelah terbentuk | Penembusan wick saja: {wick} | Penutupan di atas zona: {len(close_br)}")
    for j, c in close_br:
        print(f"    -> CLOSE BREAK idx {j} {c['t'].strftime('%Y-%m-%d %H:%M')} close {c['c']:.2f}")
for i in last_sl:
    p = candles[i]["l"]
    lo, hi, tests, wick, close_br = analyse_zone("S", i, p)
    print(f"SUPPORT dari swing low idx {i} ({candles[i]['t'].strftime('%Y-%m-%d')}): zona {lo:.2f} - {hi:.2f}")
    print(f"  Diuji {tests} kali setelah terbentuk | Penembusan wick saja: {wick} | Penutupan di bawah zona: {len(close_br)}")
    for j, c in close_br:
        print(f"    -> CLOSE BREAK idx {j} {c['t'].strftime('%Y-%m-%d %H:%M')} close {c['c']:.2f}")

# Role reversal check: zona support terakhir yang ditembus close lalu jadi resistance?
print("\n=== CATATAN ROLE REVERSAL (cek jujur) ===")
for i in last_sl:
    p = candles[i]["l"]
    lo, hi = p * (1 - ZONE), p * (1 + ZONE)
    broken = [j for j in range(i + 1, N) if candles[j]["c"] < lo]
    if broken:
        j0 = broken[0]
        retest = [j for j in range(j0 + 1, N) if candles[j]["h"] >= lo and candles[j]["c"] <= hi]
        print(f"Support idx {i} ({p:.2f}) ditembus close pertama idx {j0} ({candles[j0]['t'].strftime('%Y-%m-%d %H:%M')}, close {candles[j0]['c']:.2f}).")
        print(f"  Retest dari bawah sesudahnya: {len(retest)} candle menyentuh zona dari bawah dan close di dalam/di bawahnya -> zona bertindak sebagai resistance baru." if retest else
              "  Tidak ada retest dari bawah yang tercatat dalam data setelah penembusan.")
    else:
        print(f"Support idx {i} ({p:.2f}) BELUM pernah ditembus dengan penutupan candle dalam data.")

print("\n=== INVALIDASI (pembatalan asumsi) ===")
print("Asumsi support/resistance batal jika ada candle H4 yang MENUTUP di luar zona")
print("(close di atas batas atas resistance / di bawah batas bawah support),")
print("bukan sekadar wick. Setelah close break, tunggu retest untuk konfirmasi role reversal.")
