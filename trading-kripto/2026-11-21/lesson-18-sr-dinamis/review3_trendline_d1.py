#!/usr/bin/env python3
"""
L18 R3 — Review variasi: ETH/USDT D1 (timeframe BERBEDA dari R1/R2): Trendline dan Channel (ETH/USDT D1, paper)
Data: data/ethusdt_1d.json (200 candle Binance H4, 2026-10-18 s/d 2026-11-21).
Metode (tanpa look-ahead):
- Swing low/high: fractal window-2.
- Trendline NAIK: pasangan swing low (i<j), low_j > low_i, jarak >= 5 candle.
  Dilaporkan DUA garis: (A) yang paling banyak disentuh SEBELUM penutupan
  pertama di bawah garis, dan (B) pasangan naik TERAKHIR (paling baru).
- Sentuhan dihitung HANYA sampai penutupan pertama di bawah garis (setelah
  garis jebol, sentuhan berikutnya tidak lagi valid sebagai pantulan garis itu).
- Pantulan: close di atas garis (pantulan close) vs low menembus garis tapi
  close kembali di atas (hanya wick).
- Channel: garis atas paralel lewat swing high PERTAMA setelah titik ke-2
  yang jaraknya >= 40 USDT dari garis bawah; sentuhan dihitung SETELAH
  titik jangkar itu (tanpa look-ahead).
- Rencana bila close di luar garis bawah: tercantum di akhir.
"""
import json
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21"
with open(f"{BASE}/data/ethusdt_1d.json") as f:
    raw = json.load(f)

candles = []
for k in raw:
    candles.append({
        "t": datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc),
        "o": float(k[1]), "h": float(k[2]), "l": float(k[3]), "c": float(k[4]),
        "v": float(k[5]),
    })
N = len(candles)
print(f"Data: ETH/USDT D1, {N} candle, {candles[0]['t']} s/d {candles[-1]['t']}")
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

print(f"Total swing low: {len(swing_lows)}, swing high: {len(swing_highs)}")
print("Swing low (10 terakhir):")
for i in swing_lows[-10:]:
    print(f"  idx {i} | {candles[i]['t'].strftime('%Y-%m-%d %H:%M')} | low {candles[i]['l']:.2f}")

TOL = 0.005  # +/-0,5% untuk sentuhan garis

def line_value(p1, p2, x):
    (x1, y1), (x2, y2) = p1, p2
    return y1 + (y2 - y1) * (x - x1) / (x2 - x1)

def analyse_lower(p1, p2, start_idx):
    """Sentuhan garis bawah + penutupan pertama di bawah garis.
    Sentuhan hanya dihitung sampai penutupan pertama di bawah garis."""
    touches = []
    first_break = None
    for k in range(start_idx + 1, N):
        lv = line_value(p1, p2, k)
        c = candles[k]
        if first_break is None and c["c"] < lv:
            first_break = (k, c, lv)
            break
        if abs(c["l"] - lv) <= lv * TOL:
            touches.append((k, c, c["c"] > lv, lv))
    return touches, first_break

def report_trendline(label, i, j):
    li, lj = candles[i]["l"], candles[j]["l"]
    p1, p2 = (i, li), (j, lj)
    slope = (lj - li) / (j - i)
    touches, first_break = analyse_lower(p1, p2, j)
    print(f"\n=== {label} ===")
    print(f"Titik 1: idx {i} | {candles[i]['t'].strftime('%Y-%m-%d %H:%M')} | low {li:.2f}")
    print(f"Titik 2: idx {j} | {candles[j]['t'].strftime('%Y-%m-%d %H:%M')} | low {lj:.2f}")
    print(f"Kemiringan: +{slope:.2f} USDT per candle D1")
    n_close = sum(1 for _, _, bc, _ in touches if bc)
    print(f"Sentuhan garis bawah SEBELUM garis jebol: {len(touches)}x "
          f"(pantulan close {n_close}x, hanya wick {len(touches)-n_close}x)")
    for k, c, bc, lv in touches:
        print(f"    -> idx {k} {c['t'].strftime('%Y-%m-%d %H:%M')} low {c['l']:.2f} (garis {lv:.2f}) close {c['c']:.2f} | {'pantulan close' if bc else 'wick saja'}")
    if first_break:
        k, c, lv = first_break
        print(f"GARIS JEBOL (close pertama di bawah garis): idx {k} {c['t'].strftime('%Y-%m-%d %H:%M')} close {c['c']:.2f} (garis {lv:.2f})")
    else:
        print("Garis BELUM PERNAH ditembus dengan penutupan candle sampai akhir data.")
    return p1, p2, first_break

# (A) pasangan naik dengan sentuhan terbanyak sebelum jebol
best = None
for a in range(len(swing_lows)):
    for b in range(a + 1, len(swing_lows)):
        i, j = swing_lows[a], swing_lows[b]
        if j - i < 5 or candles[j]["l"] <= candles[i]["l"]:
            continue
        p1, p2 = (i, candles[i]["l"]), (j, candles[j]["l"])
        touches, fb = analyse_lower(p1, p2, j)
        score = len(touches)
        if best is None or score > best[0]:
            best = (score, i, j)
_, bi, bj = best
p1a, p2a, fba = report_trendline("TRENDLINE NAIK (A) — sentuhan terbanyak sebelum jebol", bi, bj)

# (B) pasangan naik TERAKHIR
pairs = [(swing_lows[a], swing_lows[b]) for a in range(len(swing_lows))
         for b in range(a + 1, len(swing_lows))
         if swing_lows[b] - swing_lows[a] >= 5 and candles[swing_lows[b]]["l"] > candles[swing_lows[a]]["l"]]
li_, lj_ = pairs[-1]
p1b, p2b, fbb = report_trendline("TRENDLINE NAIK (B) — pasangan naik TERAKHIR (paling baru)", li_, lj_)

# CHANNEL dari garis (A): jangkar = swing high pertama setelah titik 2, offset >= 40
print("\n=== CHANNEL (garis atas paralel, dari trendline A) ===")
anchor = None
for h in swing_highs:
    if h > bj:
        off = candles[h]["h"] - line_value(p1a, p2a, h)
        if off >= 40:
            anchor = (h, off)
            break
if anchor is None:
    print("Tidak ada swing high >= 40 USDT di atas garis bawah setelah titik 2 — channel tidak bisa digambar.")
else:
    h_idx, offset = anchor
    up1 = (p1a[0], p1a[1] + offset)
    up2 = (p2a[0], p2a[1] + offset)
    print(f"Jangkar garis atas: swing high idx {h_idx} | {candles[h_idx]['t'].strftime('%Y-%m-%d %H:%M')} | high {candles[h_idx]['h']:.2f}")
    print(f"Lebar channel (offset vertikal): {offset:.2f} USDT")
    touches_up = []
    first_break_up = None
    for k in range(h_idx + 1, N):
        lv = line_value(up1, up2, k)
        c = candles[k]
        if first_break_up is None and c["c"] > lv:
            first_break_up = (k, c, lv)
            break
        if abs(c["h"] - lv) <= lv * TOL:
            touches_up.append((k, c, c["c"] < lv, lv))
    n_close = sum(1 for _, _, bc, _ in touches_up if bc)
    print(f"Sentuhan garis atas SETELAH jangkar, sebelum jebol: {len(touches_up)}x "
          f"(pantulan close {n_close}x, hanya wick {len(touches_up)-n_close}x)")
    for k, c, bc, lv in touches_up:
        print(f"    -> idx {k} {c['t'].strftime('%Y-%m-%d %H:%M')} high {c['h']:.2f} (garis {lv:.2f}) close {c['c']:.2f} | {'pantulan close' if bc else 'wick saja'}")
    if first_break_up:
        k, c, lv = first_break_up
        print(f"GARIS ATAS JEBOL (close pertama di atas garis): idx {k} {c['t'].strftime('%Y-%m-%d %H:%M')} close {c['c']:.2f} (garis {lv:.2f})")
    else:
        print("Garis atas BELUM PERNAH ditembus dengan penutupan candle sampai akhir data.")

print("\n=== RENCANA JIKA HARGA MENUTUP DI LUAR GARIS BAWAH ===")
print("1. Penutupan D1 di bawah garis bawah = trendline naik GAGAL (wick saja belum cukup).")
print("2. Jangan langsung short: tunggu retest garis dari bawah — bila retest ditolak")
print("   (close tetap di bawah garis), garis berubah jadi resistance dinamis.")
print("3. Batalkan bias naik; acu ke support horizontal berikutnya (L10: zona")
print("   1575.93-1587.01; di bawah itu tidak ada zona teruji dalam data D1 ini).")
print("Paper only — tanpa order nyata, tanpa uang asli.")

print("\n=== KUIS PUTARAN 1 (verifikasi) ===")
print("Pertanyaan: Trendline uptrend yang valid umumnya ditarik dengan cara apa?")
print("Opsi 0: Menghubungkan dua atau lebih swing low yang makin tinggi")
print("Opsi 1: Menghubungkan harga penutupan acak tanpa pola")
print("Opsi 2: Hanya memakai satu titik harga")
print("Opsi 3: Menggambar garis horizontal saja")
print("Jawaban: indeks 0 — BENAR. Sesuai materi: trendline naik menghubungkan dua")
print("atau lebih swing low yang makin tinggi; makin banyak titik sentuh, makin diperhatikan.")
