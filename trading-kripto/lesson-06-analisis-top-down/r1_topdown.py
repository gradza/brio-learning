#!/usr/bin/env python3
"""
Pelajaran 6 — Analisis Top-Down (Putaran 1)
Data NYATA BTC/USDT dari Binance public market data (data-api.binance.vision,
mirror resmi data Binance; api.binance.com mengembalikan HTTP 451 dari VM ini).
Tidak ada API key, tidak ada order nyata — PAPER SAJA.
Langkah: 1) Bias D1 (struktur HH/HL vs LH/LL + harga vs EMA200),
         2) Dua zona H1 searah bias, 3) Dua momen M15 saat harga mendekati zona.
Tanggal analisis: 2026-11-20 (data sampai candle terakhir yang tersedia).
"""
import json, urllib.request
from datetime import datetime, timezone

BASE = "https://data-api.binance.vision/api/v3/klines"

def klines(symbol, interval, limit):
    url = f"{BASE}?symbol={symbol}&interval={interval}&limit={limit}"
    req = urllib.request.Request(url, headers={"User-Agent": "brio-belajar/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = json.loads(r.read())
    # [open_time, open, high, low, close, volume, close_time, ...]
    out = []
    for k in raw:
        out.append({
            "t": datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc),
            "o": float(k[1]), "h": float(k[2]), "l": float(k[3]),
            "c": float(k[4]), "v": float(k[5]),
        })
    return out

def ema(closes, period):
    k = 2 / (period + 1)
    e = sum(closes[:period]) / period
    vals = [None] * (period - 1) + [e]
    for c in closes[period:]:
        e = c * k + e * (1 - k)
        vals.append(e)
    return vals

def fmt_ts(dt):
    return dt.strftime("%Y-%m-%d %H:%M UTC")

# ------------------------------------------------------------------ 1) D1
d1 = klines("BTCUSDT", "1d", 250)
closes = [c["c"] for c in d1]
ema200 = ema(closes, 200)
last = d1[-1]
last_ema200 = ema200[-1]

# Struktur: bandingkan swing high/low 30 candle terakhir vs 30 sebelumnya
recent = d1[-30:]
prev = d1[-60:-30]
rh, rl = max(c["h"] for c in recent), min(c["l"] for c in recent)
ph, pl = max(c["h"] for c in prev), min(c["l"] for c in prev)
# Higher highs / higher lows sederhana pada 10 candle terakhir vs 10 sebelumnya
r10, p10 = d1[-10:], d1[-20:-10]
hh = max(c["h"] for c in r10) > max(c["h"] for c in p10)
hl = min(c["l"] for c in r10) > min(c["l"] for c in p10)
lh = max(c["h"] for c in r10) < max(c["h"] for c in p10)
ll = min(c["l"] for c in r10) < min(c["l"] for c in p10)

print("=" * 76)
print("PELAJARAN 6 — ANALISIS TOP-DOWN | PUTARAN 1 | BTC/USDT (data Binance)")
print("=" * 76)
print(f"\n[1] HTF — DAILY (D1), {len(d1)} candle, terakhir {fmt_ts(last['t'])}")
print(f"    Harga terakhir (close D1): ${last['c']:,.2f}")
print(f"    EMA 200 (D1)             : ${last_ema200:,.2f}")
print(f"    Harga vs EMA200          : {'DI ATAS' if last['c'] > last_ema200 else 'DI BAWAH'} "
      f"EMA200 ({(last['c']/last_ema200-1)*100:+.2f}%)")
print(f"    Swing 30D terakhir: high ${rh:,.0f} / low ${rl:,.0f}")
print(f"    Swing 30D sebelumnya: high ${ph:,.0f} / low ${pl:,.0f}")
print(f"    10 candle terakhir vs 10 sebelumnya: HH={hh} HL={hl} LH={lh} LL={ll}")
if hh and hl:
    struktur = "Higher High + Higher Low -> struktur BULLISH"
elif lh and ll:
    struktur = "Lower High + Lower Low -> struktur BEARISH"
elif ll and not hh:
    struktur = "Lower Low tanpa Higher High -> struktur BEARISH (lemah)"
else:
    struktur = "Campuran / transisi — tidak ada struktur bersih"
print(f"    Struktur: {struktur}")

if last["c"] > last_ema200 and (hh and hl):
    bias = "LONG (bullish)"
elif last["c"] < last_ema200 and (lh and ll):
    bias = "SHORT (bearish)"
elif last["c"] < last_ema200:
    bias = "BEARISH (harga di bawah EMA200; struktur tidak bullish)"
elif last["c"] > last_ema200:
    bias = "BULLISH (harga di atas EMA200; struktur tidak bearish)"
else:
    bias = "NETRAL"
print(f"    ==> BIAS HTF (D1): {bias}")

# ------------------------------------------------------------------ 2) H1
h1 = klines("BTCUSDT", "1h", 240)  # 10 hari terakhir
print(f"\n[2] MTF — HOURLY (H1), {len(h1)} candle, {fmt_ts(h1[0]['t'])} s/d {fmt_ts(h1[-1]['t'])}")
print(f"    Harga H1 terakhir: ${h1[-1]['c']:,.2f} | "
      f"range 10 hari: ${min(c['l'] for c in h1):,.0f} - ${max(c['h'] for c in h1):,.0f}")

# Zona = area di mana harga berulang kali berbalik / berkonsolidasi.
# Cari secara sederhana: kelompokkan low H1 (untuk zona demand) dan high H1
# (untuk zona supply) dalam bucket $500, hitung berapa candle menyentuh bucket.
from collections import Counter
def zones(candles, key, n=2):
    buckets = Counter()
    for c in candles:
        buckets[int(c[key] // 500) * 500] += 1
    return buckets.most_common(n)

print("    Bucket low H1 tersering (calon zona demand/support):")
for b, cnt in zones(h1, "l", 4):
    print(f"      ${b:,} - ${b+500:,}  (disentuh {cnt}x)")
print("    Bucket high H1 tersering (calon zona supply/resistance):")
for b, cnt in zones(h1, "h", 4):
    print(f"      ${b:,} - ${b+500:,}  (disentuh {cnt}x)")

# ------------------------------------------------------------------ 3) M15
m15 = klines("BTCUSDT", "15m", 672)  # 7 hari terakhir
print(f"\n[3] LTF — M15, {len(m15)} candle, {fmt_ts(m15[0]['t'])} s/d {fmt_ts(m15[-1]['t'])}")
print(f"    Harga M15 terakhir: ${m15[-1]['c']:,.2f}")

with open("r1_data_mentah.json", "w", encoding="utf-8") as f:
    json.dump({"d1": d1, "h1": h1, "m15": m15, "bias": bias,
               "ema200_d1": last_ema200, "harga_d1": last["c"]},
              f, default=str, indent=1)
print("\nData mentah disimpan: r1_data_mentah.json "
      f"(D1={len(d1)}, H1={len(h1)}, M15={len(m15)} candle)")
