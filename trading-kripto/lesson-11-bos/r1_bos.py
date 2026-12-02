"""L11 R1 — BoS (Break of Structure), BTC/USDT H4, 30 candle terakhir.
Data nyata: data/btcusdt_4h.json (klines publik Binance, 200 candle).
Metode: swing high/low = pivot dengan 2 candle di tiap sisi (high tertinggi /
low terendah dalam jendela i-2..i+2). Swing diberi label HH/HL/LH/LL dengan
membandingkan ke swing sejenis sebelumnya. BoS = PENUTUPAN candle menembus
swing high (uptrend) / swing low (downtrend) sebelumnya; wick saja bukan BoS.
EMA20 dipakai sebagai penentu bias bila struktur choppy.
Paper only — tanpa order, tanpa API key.
"""
import json, os
from datetime import datetime, timezone, timedelta

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data", "btcusdt_4h.json")
WIB = timezone(timedelta(hours=7))

raw = json.load(open(DATA))
candles = [{
    "t": datetime.fromtimestamp(c[0]/1000, tz=WIB),
    "o": float(c[1]), "h": float(c[2]), "l": float(c[3]), "c": float(c[4]),
    "v": float(c[5]),
} for c in raw]
print(f"Total candle H4: {len(candles)}")
print(f"Rentang: {candles[0]['t']} s/d {candles[-1]['t']} (WIB)")
print(f"Harga terakhir: {candles[-1]['c']:.2f} USDT")

# EMA20 atas seluruh data
def ema(prices, n=20):
    k = 2/(n+1); out=[]; e=None
    for p in prices:
        e = p if e is None else p*k + e*(1-k)
        out.append(e)
    return out
ema20 = ema([c["c"] for c in candles])
print(f"EMA20 terakhir: {ema20[-1]:.2f} | harga vs EMA20: "
      f"{'DI ATAS (bias naik)' if candles[-1]['c']>ema20[-1] else 'DI BAWAH (bias turun)'} "
      f"| EMA20 10 candle lalu: {ema20[-11]:.2f} -> {'naik' if ema20[-1]>ema20[-11] else 'turun'}")

# --- Swing pivot (jendela 2) atas 60 candle terakhir agar swing sebelum jendela 30 ikut terlihat
W = 2
ctx = candles[-60:]
swings = []  # (idx_dalam_ctx, jenis, harga, waktu)
for i in range(W, len(ctx)-W):
    h, l = ctx[i]["h"], ctx[i]["l"]
    if h == max(c["h"] for c in ctx[i-W:i+W+1]) and h > ctx[i-1]["h"] and h > ctx[i+1]["h"]:
        swings.append((i, "HIGH", h, ctx[i]["t"]))
    if l == min(c["l"] for c in ctx[i-W:i+W+1]) and l < ctx[i-1]["l"] and l < ctx[i+1]["l"]:
        swings.append((i, "LOW", l, ctx[i]["t"]))
swings.sort(key=lambda s: s[0])

# Label HH/HL/LH/LL
last_high = last_low = None
labeled = []
for i, kind, price, t in swings:
    if kind == "HIGH":
        lab = "HH" if (last_high is None or price > last_high) else "LH"
        last_high = price
    else:
        lab = "HL" if (last_low is None or price > last_low) else "LL"
        last_low = price
    labeled.append((i, kind, lab, price, t))

print("\n=== SWING (60 candle terakhir, pivot jendela 2) ===")
for i, kind, lab, price, t in labeled:
    mark = " <-- dalam 30 candle terakhir" if i >= 30 else ""
    print(f"{t:%d %b %H:%M}  {lab} ({kind})  {price:,.2f}{mark}")

# --- BoS: penutupan menembus swing terakhir yang sudah terkonfirmasi ---
# Swing terkonfirmasi pada indeks i+W; BoS dicari pada candle setelah konfirmasi itu.
print("\n=== BoS (penutupan candle menembus swing sebelumnya) — 30 candle terakhir ===")
last30_start = len(candles) - 30
bos = []
for idx in range(len(candles)-30, len(candles)):
    # swing yang terkonfirmasi sebelum candle idx (pivot selesai di idx_sw+W <= idx)
    prior = [(i, k, lab, p, t) for (i, k, lab, p, t) in labeled
             if (len(candles)-60 + i + W) <= idx]
    if not prior:
        continue
    c = candles[idx]
    # swing high terakhir & swing low terakhir
    ph = [s for s in prior if s[1] == "HIGH"]
    pl = [s for s in prior if s[1] == "LOW"]
    if ph and c["c"] > ph[-1][3] and candles[idx-1]["c"] <= ph[-1][3]:
        bos.append(("BULLISH (uptrend)", ph[-1], c, idx))
    if pl and c["c"] < pl[-1][3] and candles[idx-1]["c"] >= pl[-1][3]:
        bos.append(("BEARISH (downtrend)", pl[-1], c, idx))

# Saring: BoS bullish hanya dihitung searah tren naik (EMA20 naik / harga>EMA20
# atau swing low terakhir HL); bearish sebaliknya. Tampilkan semua lalu beri label searah/tidak.
for arah, sw, c, idx in bos:
    i, kind, lab, price, t = sw
    searah = (arah.startswith("BULLISH") and c["c"] > ema20[idx]) or \
             (arah.startswith("BEARISH") and c["c"] < ema20[idx])
    print(f"{c['t']:%d %b %H:%M}  BoS {arah} menembus {lab} {price:,.2f} "
          f"| close {c['c']:,.2f} (wick high {c['h']:,.2f} / low {c['l']:,.2f}) "
          f"| penutupan, BUKAN wick saja | searah EMA20: {'YA' if searah else 'TIDAK'}")
    nxt = candles[idx+1:idx+4]
    for j, n in enumerate(nxt, 1):
        print(f"    +{j} candle ({n['t']:%d %b %H:%M}): close {n['c']:,.2f} "
              f"({'lanjut searah' if (n['c']>c['c']) == arah.startswith('BULLISH') else 'berbalik/ragu'})")
    if not nxt:
        print("    (candle terakhir data — belum ada 3 candle berikutnya)")
print(f"\nJumlah BoS penutupan dalam 30 candle terakhir: {len(bos)}")

# Wick-only: candle yang high/low menembus swing tapi close kembali ke dalam
print("\n=== Penembusan WICK SAJA (bukan BoS — close kembali ke dalam) ===")
n_wick = 0
for idx in range(len(candles)-30, len(candles)):
    prior = [(i, k, lab, p, t) for (i, k, lab, p, t) in labeled
             if (len(candles)-60 + i + W) <= idx]
    ph = [s for s in prior if s[1] == "HIGH"]; pl = [s for s in prior if s[1] == "LOW"]
    c = candles[idx]
    if ph and c["h"] > ph[-1][3] and c["c"] <= ph[-1][3]:
        print(f"{c['t']:%d %b %H:%M}  wick high {c['h']:,.2f} menembus {ph[-1][2]} {ph[-1][3]:,.2f}, "
              f"close kembali {c['c']:,.2f} — BUKAN BoS")
        n_wick += 1
    if pl and c["l"] < pl[-1][3] and c["c"] >= pl[-1][3]:
        print(f"{c['t']:%d %b %H:%M}  wick low {c['l']:,.2f} menembus {pl[-1][2]} {pl[-1][3]:,.2f}, "
              f"close kembali {c['c']:,.2f} — BUKAN BoS")
        n_wick += 1
print(f"Jumlah wick-only: {n_wick}")

print("\n=== 30 CANDLE TERAKHIR (ringkas) ===")
for c in candles[-30:]:
    print(f"{c['t']:%d %b %H:%M}  O {c['o']:,.2f}  H {c['h']:,.2f}  L {c['l']:,.2f}  C {c['c']:,.2f}")
