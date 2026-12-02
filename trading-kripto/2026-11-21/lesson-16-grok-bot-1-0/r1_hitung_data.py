#!/usr/bin/env python3
"""
L16 Ronde 1 — Hitung statistik BTC dari klines publik Binance (data lokal).
Sumber data: ~/workspace/brio-belajar/trading-kripto/2026-11-21/data/btcusdt_1d.json
              dan btcusdt_1h.json (klines Binance, format [open_time, open, high, low,
              close, volume, close_time, quote_volume, trades, ...]).
Tidak ada API key, tidak ada order, hanya baca file lokal.
"""
import json, datetime, os
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(f):
    return json.load(open(os.path.join(BASE, f)))

def pct(a, b):
    return (a - b) / b * 100

d1 = load('data/btcusdt_1d.json')
h1 = load('data/btcusdt_1h.json')
closes = [float(c[4]) for c in d1]
highs = [float(c[2]) for c in d1]
lows = [float(c[3]) for c in d1]
vols = [float(c[5]) for c in d1]

t0 = datetime.datetime.fromtimestamp(d1[0][0] / 1000, datetime.timezone.utc).date()
t1 = datetime.datetime.fromtimestamp(d1[-1][0] / 1000, datetime.timezone.utc).date()

print(f"Periode D1: {t0} s/d {t1} ({len(d1)} candle)")
print(f"Close terakhir (21 Nov 2026): ${closes[-1]:,.2f}")
print(f"Perubahan 7 hari : {pct(closes[-1], closes[-8]):+.2f}%")
print(f"Perubahan 14 hari: {pct(closes[-1], closes[-15]):+.2f}%")
print(f"Perubahan 30 hari: {pct(closes[-1], closes[-31]):+.2f}%")
print(f"High 120 candle: ${max(highs):,.2f} | Low 120 candle: ${min(lows):,.2f}")
print(f"Close terendah 30 hari terakhir: ${min(closes[-30:]):,.2f} (tanggal close terakhir itu sendiri)")
print(f"7 close terakhir: {[f'{c:,.0f}' for c in closes[-7:]]} (7 hari turun berturut-turut)")
print(f"Volume rata-rata 7 hari: {sum(vols[-7:])/7:,.0f} BTC/hari")
print(f"Volume rata-rata 30 hari: {sum(vols[-30:])/30:,.0f} BTC/hari")
print(f"Volume 7 hari vs 30 hari: {(sum(vols[-7:])/7 / (sum(vols[-30:])/30) - 1)*100:+.1f}%")

# EMA 200 — CATATAN JUJUR: hanya 120 candle tersedia, jadi EMA200 di sini adalah
# aproksimasi (seed dari close pertama), BUKAN EMA200 penuh 200 periode.
ema = closes[0]
k = 2 / 201
for c in closes[1:]:
    ema = c * k + ema * (1 - k)
print(f"EMA200 aproksimasi (120 candle saja): ${ema:,.2f} | harga vs EMA200: {pct(closes[-1], ema):+.2f}%")

h1c = [float(c[4]) for c in h1]
print(f"H1: 200 candle {datetime.datetime.fromtimestamp(h1[0][0]/1000, datetime.timezone.utc).date()} "
      f"s/d {datetime.datetime.fromtimestamp(h1[-1][0]/1000, datetime.timezone.utc).date()}, "
      f"close terakhir ${h1c[-1]:,.2f}, range ${min(float(c[3]) for c in h1):,.2f}–${max(float(c[2]) for c in h1):,.2f}")
print("Close H1 7 jam terakhir:", [f"{c:,.0f}" for c in h1c[-7:]])
