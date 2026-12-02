#!/usr/bin/env python3
"""
L10 R2 — Review variasi: S/R Horizontal ETH/USDT H1 (data BERBEDA dari R1)
Data: data/ethusdt_1h.json (200 candle Binance H1).
Metode sama seperti R1 (fractal window-2, zona +/-0,35%), diterapkan ke H1.
Sudut baru: bandingkan kekuatan zona H1 vs H4 (R1) — apakah zona yang sama
muncul di kedua timeframe, dan apakah close-break di H1 juga terjadi di H4.
"""
import json
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21"
with open(f"{BASE}/data/ethusdt_1h.json") as f:
    raw = json.load(f)

candles = []
for k in raw:
    candles.append({
        "t": datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc),
        "o": float(k[1]), "h": float(k[2]), "l": float(k[3]), "c": float(k[4]),
        "v": float(k[5]),
    })
N = len(candles)
print(f"Data: ETH/USDT H1, {N} candle, {candles[0]['t']} s/d {candles[-1]['t']}")
print(f"Harga terakhir: {candles[-1]['c']:.2f} USDT\n")

W = 2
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

ZONE = 0.0035

def analyse_zone(kind, idx, price):
    lo, hi = price * (1 - ZONE), price * (1 + ZONE)
    tests = 0
    wick_only_breaks = 0
    close_breaks = []
    for j in range(idx + 1, N):
        c = candles[j]
        touched = False
        if kind == "R":
            if c["h"] >= lo:
                touched = True
            if c["h"] > hi and c["c"] <= hi:
                wick_only_breaks += 1
            if c["c"] > hi:
                close_breaks.append((j, c))
        else:
            if c["l"] <= hi:
                touched = True
            if c["l"] < lo and c["c"] >= lo:
                wick_only_breaks += 1
            if c["c"] < lo:
                close_breaks.append((j, c))
        if touched:
            tests += 1
    return lo, hi, tests, wick_only_breaks, close_breaks

print(f"\n=== ZONA (+/- {ZONE*100:.2f}%) DAN PENGUJIAN (H1) ===")
for i in last_sh:
    p = candles[i]["h"]
    lo, hi, tests, wick, close_br = analyse_zone("R", i, p)
    print(f"RESISTANCE swing high idx {i} ({candles[i]['t'].strftime('%Y-%m-%d %H:%M')}): zona {lo:.2f} - {hi:.2f}")
    print(f"  Diuji {tests}x | wick saja: {wick} | close di atas zona: {len(close_br)}")
    for j, c in close_br:
        print(f"    -> CLOSE BREAK idx {j} {c['t'].strftime('%Y-%m-%d %H:%M')} close {c['c']:.2f}")
for i in last_sl:
    p = candles[i]["l"]
    lo, hi, tests, wick, close_br = analyse_zone("S", i, p)
    print(f"SUPPORT swing low idx {i} ({candles[i]['t'].strftime('%Y-%m-%d %H:%M')}): zona {lo:.2f} - {hi:.2f}")
    print(f"  Diuji {tests}x | wick saja: {wick} | close di bawah zona: {len(close_br)}")
    for j, c in close_br:
        print(f"    -> CLOSE BREAK idx {j} {c['t'].strftime('%Y-%m-%d %H:%M')} close {c['c']:.2f}")

print("\n=== BANDINGKAN DENGAN R1 (H4) ===")
print("R1 H4: support 1745.26-1757.52 dan 1726.77-1738.89 jebol close pada 2026-11-20 12:00 UTC;")
print("support terakhir yang utuh 1575.93-1587.01. Cek apakah zona-zona H1 di atas tumpang tindih")
print("dengan zona H4 tersebut (zona yang sama di dua timeframe = lebih kuat).")
# overlap check
h4_zones = [(1837.04, 1849.94), (1829.57, 1842.43), (1811.21, 1823.93),
            (1745.26, 1757.52), (1726.77, 1738.89), (1575.93, 1587.01)]
for i in last_sh + last_sl:
    p = candles[i]["h"] if i in last_sh else candles[i]["l"]
    lo, hi = p * (1 - ZONE), p * (1 + ZONE)
    for zlo, zhi in h4_zones:
        if lo <= zhi and hi >= zlo:
            print(f"  Zona H1 {lo:.2f}-{hi:.2f} (idx {i}) TUMPANG TINDIH dengan zona H4 {zlo:.2f}-{zhi:.2f}")
print("  (baris di atas = zona yang sama di H1 dan H4, lebih kuat karena multi-timeframe)")

print("\n=== KUIS LATIHAN (data nyata H1) ===")
# Ambil support terakhir, hitung berapa kali diuji dan apakah sudah close-break
i = last_sl[-1]
p = candles[i]["l"]
lo, hi, tests, wick, close_br = analyse_zone("S", i, p)
print(f"Support terakhir H1: zona {lo:.2f}-{hi:.2f} (swing low {candles[i]['t'].strftime('%Y-%m-%d %H:%M')}, low {p:.2f}).")
print(f"Diuji {tests}x setelah terbentuk, wick-break {wick}x, close-break {len(close_br)}x.")
print("Pertanyaan: support ini sudah berapa kali diuji dan apakah sudah ditembus dengan penutupan candle?")
print(f"Jawaban (dihitung dari data): diuji {tests}x; close-break {len(close_br)}x -> {'BELUM ditembus close, zona masih utuh' if not close_br else 'SUDAH ditembus close, zona gagal'}.")

print("\n=== INVALIDASI ===")
print("Asumsi batal bila candle H1 MENUTUP di luar zona (close di atas batas atas")
print("resistance / di bawah batas bawah support). Wick saja = false break, belum batal.")
