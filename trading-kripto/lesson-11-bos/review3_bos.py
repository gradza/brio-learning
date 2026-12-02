"""L11 R3 — BoS, variasi BERBEDA dari R1: SOL/USDT H4 (bukan BTC/ETH), 30 candle terakhir.
Data nyata: data/ethusdt_4h.json (klines publik Binance, 200 candle).
Metode sama seperti R1: swing pivot jendela 2, label HH/HL/LH/LL, BoS = PENUTUPAN
candle menembus swing sebelumnya; wick saja bukan BoS. EMA20 sebagai penentu bias.
Paper only — tanpa order, tanpa API key.
CATATAN: aksi Space generateReviewRound tidak dapat dipanggil dari sesi subagent ini
(namespace artifact hanya berisi restore/share/unshare; invoke_action tidak tersedia),
jadi latihan R2 ini adalah variasi mandiri yang setara; koordinator menandai Space.
"""
import json, os
from datetime import datetime, timezone, timedelta

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SYMBOL, TF, FILE = "SOL/USDT", "H4", "solusdt_4h.json"
WIB = timezone(timedelta(hours=7))

raw = json.load(open(os.path.join(BASE, "data", FILE)))
candles = [{"t": datetime.fromtimestamp(c[0]/1000, tz=WIB), "o": float(c[1]),
            "h": float(c[2]), "l": float(c[3]), "c": float(c[4])} for c in raw]
print(f"{SYMBOL} {TF} — total {len(candles)} candle, {candles[0]['t']} s/d {candles[-1]['t']} (WIB)")
print(f"Harga terakhir: {candles[-1]['c']:.2f} USDT")

def ema(prices, n=20):
    k = 2/(n+1); out = []; e = None
    for p in prices:
        e = p if e is None else p*k + e*(1-k)
        out.append(e)
    return out
ema20 = ema([c["c"] for c in candles])
print(f"EMA20 terakhir: {ema20[-1]:.2f} | harga {'DI ATAS' if candles[-1]['c']>ema20[-1] else 'DI BAWAH'} EMA20 "
      f"| EMA20 10 candle lalu {ema20[-11]:.2f} -> {'naik' if ema20[-1]>ema20[-11] else 'turun'}")

W = 2
ctx = candles[-60:]
swings = []
for i in range(W, len(ctx)-W):
    h, l = ctx[i]["h"], ctx[i]["l"]
    if h == max(c["h"] for c in ctx[i-W:i+W+1]) and h > ctx[i-1]["h"] and h > ctx[i+1]["h"]:
        swings.append((i, "HIGH", h, ctx[i]["t"]))
    if l == min(c["l"] for c in ctx[i-W:i+W+1]) and l < ctx[i-1]["l"] and l < ctx[i+1]["l"]:
        swings.append((i, "LOW", l, ctx[i]["t"]))
swings.sort(key=lambda s: s[0])
last_high = last_low = None
labeled = []
for i, kind, price, t in swings:
    if kind == "HIGH":
        lab = "HH" if (last_high is None or price > last_high) else "LH"; last_high = price
    else:
        lab = "HL" if (last_low is None or price > last_low) else "LL"; last_low = price
    labeled.append((i, kind, lab, price, t))
print("\n=== SWING (60 candle terakhir) ===")
for i, kind, lab, price, t in labeled:
    print(f"{t:%d %b %H:%M}  {lab} ({kind})  {price:,.2f}" + (" <-- 30 terakhir" if i >= 30 else ""))

print("\n=== BoS penutupan — 30 candle terakhir ===")
bos = []
for idx in range(len(candles)-30, len(candles)):
    prior = [(i, k, lab, p, t) for (i, k, lab, p, t) in labeled if (len(candles)-60+i+W) <= idx]
    if not prior: continue
    c = candles[idx]
    ph = [s for s in prior if s[1] == "HIGH"]; pl = [s for s in prior if s[1] == "LOW"]
    if ph and c["c"] > ph[-1][3] and candles[idx-1]["c"] <= ph[-1][3]:
        bos.append(("BULLISH", ph[-1], c, idx))
    if pl and c["c"] < pl[-1][3] and candles[idx-1]["c"] >= pl[-1][3]:
        bos.append(("BEARISH", pl[-1], c, idx))
for arah, sw, c, idx in bos:
    i, kind, lab, price, t = sw
    searah = (arah == "BULLISH" and c["c"] > ema20[idx]) or (arah == "BEARISH" and c["c"] < ema20[idx])
    print(f"{c['t']:%d %b %H:%M}  BoS {arah} menembus {lab} {price:,.2f} | close {c['c']:,.2f} "
          f"(wick {'high' if arah=='BULLISH' else 'low'} {c['h'] if arah=='BULLISH' else c['l'] :,.2f}) "
          f"| penutupan, BUKAN wick saja | searah EMA20: {'YA' if searah else 'TIDAK'}")
    for j, n in enumerate(candles[idx+1:idx+4], 1):
        print(f"    +{j} ({n['t']:%d %b %H:%M}): close {n['c']:,.2f}")
    if idx == len(candles)-1: print("    (candle terakhir data — belum ada candle berikut)")
print(f"Jumlah BoS penutupan dalam 30 candle terakhir: {len(bos)}")
print("\n=== Wick-only (bukan BoS) ===")
n_w = 0
for idx in range(len(candles)-30, len(candles)):
    prior = [(i, k, lab, p, t) for (i, k, lab, p, t) in labeled if (len(candles)-60+i+W) <= idx]
    ph = [s for s in prior if s[1] == "HIGH"]; pl = [s for s in prior if s[1] == "LOW"]
    c = candles[idx]
    if ph and c["h"] > ph[-1][3] and c["c"] <= ph[-1][3]:
        print(f"{c['t']:%d %b %H:%M} wick high {c['h']:,.2f} menembus {ph[-1][2]} {ph[-1][3]:,.2f}, close kembali {c['c']:,.2f}"); n_w += 1
    if pl and c["l"] < pl[-1][3] and c["c"] >= pl[-1][3]:
        print(f"{c['t']:%d %b %H:%M} wick low {c['l']:,.2f} menembus {pl[-1][2]} {pl[-1][3]:,.2f}, close kembali {c['c']:,.2f}"); n_w += 1
print(f"Jumlah wick-only: {n_w}")
