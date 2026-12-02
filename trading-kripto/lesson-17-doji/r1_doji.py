"""
L17 R1 — Doji dan Indecision (paper, data nyata).
Sumber data: data/btcusdt_1h.json — klines publik Binance (data-api.binance.vision),
setara fetch_ohlcv CCXT; CCXT tidak terpasang di VM ini. Tanpa API key, tanpa order.
Definisi doji (diterapkan konsisten ke semua candle):
  body = |close-open|, range = high-low; doji jika body <= 10% dari range (range > 0).
Klasifikasi jenis (dari materi: standar / long-legged / gravestone / dragonfly):
  - gravestone: sumbu atas >= 2x body DAN sumbu atas >= 60% range DAN sumbu bawah <= 15% range
  - dragonfly:  sumbu bawah >= 2x body DAN sumbu bawah >= 60% range DAN sumbu atas <= 15% range
  - long-legged: sumbu atas dan sumbu bawah masing-masing >= 2x body (dan bukan gravestone/dragonfly)
  - standar:    sisanya (sumbu atas/bawah seimbang, body sangat kecil)
Konteks:
  - Tren sebelumnya: pergerakan close 10 candle sebelum doji, dalam %:
    naik/turun >= 1,0% = "setelah tren kuat" (arahnya dicatat); < 1,0% = "ranging".
  - Dekat S/R (proxy jujur): swing high/low 50 candle terakhir sebelum doji
    (max high / min low 50 candle). Dekat jika high atau low doji berjarak <= 0,5%
    dari level itu. Ini proxy, bukan garis S/R yang digambar manual di chart.
  - 2 candle berikutnya: arah masing-masing + perubahan close doji -> close candle+2 (%).
Diambil 10 doji TERBARU dari 200 candle H1 (bukan 10 pertama) agar paling relevan.
"""
import json
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21"
with open(f"{BASE}/data/btcusdt_1h.json") as f:
    raw = json.load(f)

candles = []
for r in raw:
    candles.append({
        "t": datetime.fromtimestamp(r[0] / 1000, tz=timezone.utc),
        "open": float(r[1]), "high": float(r[2]), "low": float(r[3]),
        "close": float(r[4]), "volume": float(r[5]),
    })
print(f"Total candle H1: {len(candles)}")
print(f"Rentang: {candles[0]['t']} s.d. {candles[-1]['t']} (UTC)")
print()

def classify(c):
    body = abs(c["close"] - c["open"])
    rng = c["high"] - c["low"]
    upper = c["high"] - max(c["open"], c["close"])
    lower = min(c["open"], c["close"]) - c["low"]
    if rng <= 0:
        return None
    if body > 0.10 * rng:
        return None
    if upper >= 2 * body and upper >= 0.60 * rng and lower <= 0.15 * rng:
        jenis = "gravestone"
    elif lower >= 2 * body and lower >= 0.60 * rng and upper <= 0.15 * rng:
        jenis = "dragonfly"
    elif upper >= 2 * body and lower >= 2 * body:
        jenis = "long-legged"
    else:
        jenis = "standar"
    return {"body": body, "range": rng, "upper": upper, "lower": lower, "jenis": jenis}

dojis = []
for i, c in enumerate(candles):
    k = classify(c)
    if k:
        dojis.append((i, c, k))
print(f"Doji ditemukan di seluruh 200 candle H1: {len(dojis)} "
      f"({len(dojis)/len(candles)*100:.1f}% dari semua candle)")
from collections import Counter
print("Per jenis (semua 200 candle):", dict(Counter(k["jenis"] for _, _, k in dojis)))
print()
print("=== 10 DOJI TERBARU ===")
for n, (i, c, k) in enumerate(dojis[-10:], 1):
    # tren sebelumnya: close 10 candle sebelum doji
    c0 = candles[i - 10]["close"]
    c1 = candles[i - 1]["close"]
    move_pct = (c1 - c0) / c0 * 100
    if abs(move_pct) >= 1.0:
        konteks = f"setelah tren kuat {'naik' if move_pct > 0 else 'turun'} ({move_pct:+.2f}% dalam 10 candle sebelumnya)"
    else:
        konteks = f"ranging ({move_pct:+.2f}% dalam 10 candle sebelumnya)"
    # S/R proxy: swing high/low 50 candle sebelum doji
    window = candles[max(0, i - 50):i]
    sh = max(w["high"] for w in window)
    sl = min(w["low"] for w in window)
    near = []
    if abs(c["high"] - sh) / sh * 100 <= 0.5:
        near.append(f"dekat swing high ${sh:,.2f} (selisih {abs(c['high']-sh)/sh*100:.2f}%)")
    if abs(c["low"] - sl) / sl * 100 <= 0.5:
        near.append(f"dekat swing low ${sl:,.2f} (selisih {abs(c['low']-sl)/sl*100:.2f}%)")
    sr = "; ".join(near) if near else "tidak dekat swing high/low 50 candle terakhir"
    # 2 candle berikutnya
    nxt = []
    for j in (1, 2):
        if i + j < len(candles):
            nc = candles[i + j]
            arah = "bullish" if nc["close"] > nc["open"] else ("bearish" if nc["close"] < nc["open"] else "doji")
            nxt.append(f"candle+{j} {nc['t']:%m-%d %H:%M} {arah} close ${nc['close']:,.2f}")
        else:
            nxt.append(f"candle+{j} tidak ada (ujung data)")
    if i + 2 < len(candles):
        chg = (candles[i + 2]["close"] - c["close"]) / c["close"] * 100
        lanjut = f"Perubahan close doji -> candle+2: {chg:+.2f}%"
    else:
        lanjut = "Perubahan ke candle+2: tidak ada data"
    print(f"{n}. {c['t']:%Y-%m-%d %H:%M} UTC — {k['jenis']} | O ${c['open']:,.2f} H ${c['high']:,.2f} "
          f"L ${c['low']:,.2f} C ${c['close']:,.2f} | body ${k['body']:.2f} ({k['body']/k['range']*100:.1f}% range) "
          f"| range ${k['range']:.2f} | sumbu atas ${k['upper']:.2f} bawah ${k['lower']:.2f}")
    print(f"   Konteks: {konteks}; S/R: {sr}.")
    print(f"   Berikutnya: {'; '.join(nxt)}. {lanjut}.")
print()
print("CATATAN JUJUR: kriteria doji (body <=10% range) dan ambang klasifikasi jenis/S/R/tren")
print("adalah definisi kerja skrip ini yang dinyatakan di atas, bukan standar universal.")
print("Doji bukan sinyal reversal pasti — lihat apakah 2 candle berikutnya mengonfirmasi.")
print("Semua angka dihitung skrip ini dari klines publik Binance, bukan dikarang.")
