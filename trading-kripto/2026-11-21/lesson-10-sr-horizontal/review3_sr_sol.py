#!/usr/bin/env python3
"""
L10 R3 — Review variasi: S/R Horizontal SOL/USDT H4 (aset BERBEDA dari R1/R2)
Data: data/solusdt_4h.json (200 candle Binance H4).
Metode sama (fractal window-2, zona +/-0,35%).
Sudut baru: UJI FLIP — untuk tiap support yang ditembus close, hitung berapa
candle sesudahnya yang menyentuh zona dari bawah dan close di dalam/di
bawahnya (retest sebagai resistance baru), vs yang close kembali di atasnya
(flip gagal / zona direbut kembali).
"""
import json
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21"
with open(f"{BASE}/data/solusdt_4h.json") as f:
    raw = json.load(f)

candles = []
for k in raw:
    candles.append({
        "t": datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc),
        "o": float(k[1]), "h": float(k[2]), "l": float(k[3]), "c": float(k[4]),
        "v": float(k[5]),
    })
N = len(candles)
print(f"Data: SOL/USDT H4, {N} candle, {candles[0]['t']} s/d {candles[-1]['t']}")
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

print(f"\n=== ZONA (+/- {ZONE*100:.2f}%) DAN PENGUJIAN (SOL H4) ===")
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

print("\n=== UJI FLIP (support yang ditembus close -> jadi resistance?) ===")
for i in last_sl:
    p = candles[i]["l"]
    lo, hi = p * (1 - ZONE), p * (1 + ZONE)
    broken = [j for j in range(i + 1, N) if candles[j]["c"] < lo]
    if not broken:
        print(f"Support idx {i} ({p:.2f}): BELUM ditembus close — tidak ada flip untuk diuji.")
        continue
    j0 = broken[0]
    retest_reject = [j for j in range(j0 + 1, N) if candles[j]["h"] >= lo and candles[j]["c"] <= hi]
    reclaim = [j for j in range(j0 + 1, N) if candles[j]["c"] > hi]
    print(f"Support idx {i} ({p:.2f}) ditembus close pertama idx {j0} ({candles[j0]['t'].strftime('%Y-%m-%d %H:%M')}, close {candles[j0]['c']:.2f}).")
    print(f"  Retest dari bawah yang DITOLAK (high masuk zona tapi close di dalam/di bawah): {len(retest_reject)}x -> {'FLIP TERKONFIRMASI: zona kini resistance' if retest_reject else 'belum ada retest penolakan'}")
    for j in retest_reject[:5]:
        print(f"    -> idx {j} {candles[j]['t'].strftime('%Y-%m-%d %H:%M')} high {candles[j]['h']:.2f} close {candles[j]['c']:.2f}")
    print(f"  Candle yang close KEMBALI di atas zona (flip gagal / zona direbut): {len(reclaim)}x")
    for j in reclaim[:5]:
        print(f"    -> idx {j} {candles[j]['t'].strftime('%Y-%m-%d %H:%M')} close {candles[j]['c']:.2f}")

print("\n=== KUIS LATIHAN (data nyata SOL H4) ===")
i = last_sl[-1]
p = candles[i]["l"]
lo, hi, tests, wick, close_br = analyse_zone("S", i, p)
print(f"Support terakhir SOL H4: zona {lo:.2f}-{hi:.2f} (swing low {candles[i]['t'].strftime('%Y-%m-%d %H:%M')}, low {p:.2f}).")
print(f"Diuji {tests}x, wick-break {wick}x, close-break {len(close_br)}x.")
print("Pertanyaan: apakah support terakhir ini masih utuh, dan apa yang membatalkannya?")
print(f"Jawaban (dihitung dari data): {'MASIH UTUH' if not close_br else 'SUDAH GAGAL'} — batal bila ada candle H4 yang close di bawah {lo:.2f}.")

print("\n=== INVALIDASI ===")
print("Asumsi support batal bila candle H4 MENUTUP di bawah batas bawah zona.")
print("Setelah close-break, zona lama diuji sebagai resistance pada retest.")
