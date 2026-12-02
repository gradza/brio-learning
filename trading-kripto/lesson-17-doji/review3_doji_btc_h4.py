"""
L17 PUTARAN 3 (review) — Doji dan Indecision.
Variasi BERBEDA dari putaran 1 & 2: timeframe BERBEDA (BTC/USDT H4, bukan H1),
10 doji terbaru. Definisi sama seperti R1/R2 (dinyatakan ulang agar file mandiri):
doji jika body <= 10% range. Jenis: gravestone (sumbu atas >=2x body, >=60% range,
sumbu bawah <=15% range); dragonfly (kebalikannya); long-legged (kedua sumbu >=2x body);
standar (sisanya). Konteks: pergerakan close 10 candle sebelum doji >=1% = setelah tren
kuat, <1% = ranging. Dekat S/R = proxy swing high/low 50 candle terakhir (<=0,5%).
2 candle berikutnya dicatat arah + perubahan close.
Data: data/btcusdt_4h.json — klines publik Binance, setara fetch_ohlcv CCXT
(CCXT tidak terpasang di VM). Paper only, tanpa API key/order.
CATATAN: generateReviewRound Space TIDAK bisa dipanggil dari subagent ini
(tool artifact.invoke_action tidak tersedia), jadi latihan & kuis putaran 3 ini
disusun sendiri dari materi L17 (bukan dari server Space). reviewId server: TIDAK ADA.
"""
import json
from collections import Counter
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21"
with open(f"{BASE}/data/btcusdt_4h.json") as f:
    raw = json.load(f)
candles = [{"t": datetime.fromtimestamp(r[0] / 1000, tz=timezone.utc),
            "open": float(r[1]), "high": float(r[2]), "low": float(r[3]),
            "close": float(r[4]), "volume": float(r[5])} for r in raw]
print(f"Total candle BTC/USDT H4: {len(candles)}")
print(f"Rentang: {candles[0]['t']} s.d. {candles[-1]['t']} (UTC)\n")

def classify(c):
    body = abs(c["close"] - c["open"])
    rng = c["high"] - c["low"]
    upper = c["high"] - max(c["open"], c["close"])
    lower = min(c["open"], c["close"]) - c["low"]
    if rng <= 0 or body > 0.10 * rng:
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

dojis = [(i, c, k) for i, c in enumerate(candles) if (k := classify(c))]
print(f"Doji di seluruh 200 candle BTC H4: {len(dojis)} ({len(dojis)/len(candles)*100:.1f}%)")
print("Per jenis (semua 200 candle):", dict(Counter(k["jenis"] for _, _, k in dojis)))
print("\n=== 10 DOJI TERBARU (BTC/USDT H4) ===")
for n, (i, c, k) in enumerate(dojis[-10:], 1):
    c0, c1 = candles[i - 10]["close"], candles[i - 1]["close"]
    move = (c1 - c0) / c0 * 100
    konteks = (f"setelah tren kuat {'naik' if move > 0 else 'turun'} ({move:+.2f}% dalam 10 candle sebelumnya)"
               if abs(move) >= 1.0 else f"ranging ({move:+.2f}% dalam 10 candle sebelumnya)")
    window = candles[max(0, i - 50):i]
    sh, sl = max(w["high"] for w in window), min(w["low"] for w in window)
    near = []
    if abs(c["high"] - sh) / sh * 100 <= 0.5:
        near.append(f"dekat swing high ${sh:,.2f} (selisih {abs(c['high']-sh)/sh*100:.2f}%)")
    if abs(c["low"] - sl) / sl * 100 <= 0.5:
        near.append(f"dekat swing low ${sl:,.2f} (selisih {abs(c['low']-sl)/sl*100:.2f}%)")
    sr = "; ".join(near) if near else "tidak dekat swing high/low 50 candle terakhir"
    nxt = []
    for j in (1, 2):
        if i + j < len(candles):
            nc = candles[i + j]
            arah = "bullish" if nc["close"] > nc["open"] else ("bearish" if nc["close"] < nc["open"] else "doji")
            nxt.append(f"candle+{j} {nc['t']:%m-%d %H:%M} {arah} close ${nc['close']:,.2f}")
        else:
            nxt.append(f"candle+{j} tidak ada (ujung data)")
    lanjut = (f"Perubahan close doji -> candle+2: {(candles[i+2]['close']-c['close'])/c['close']*100:+.2f}%"
              if i + 2 < len(candles) else "Perubahan ke candle+2: tidak ada data")
    print(f"{n}. {c['t']:%Y-%m-%d %H:%M} UTC — {k['jenis']} | O ${c['open']:,.2f} H ${c['high']:,.2f} "
          f"L ${c['low']:,.2f} C ${c['close']:,.2f} | body ${k['body']:.2f} ({k['body']/k['range']*100:.1f}% range) "
          f"| range ${k['range']:.2f} | sumbu atas ${k['upper']:.2f} bawah ${k['lower']:.2f}")
    print(f"   Konteks: {konteks}; S/R: {sr}.")
    print(f"   Berikutnya: {'; '.join(nxt)}. {lanjut}.")
print("""
=== KUIS PUTARAN 3 (disusun dari materi L17; BUKAN kuis server Space) ===
Pertanyaan: Gravestone doji muncul setelah kenaikan kuat BTC tepat di bawah resistance,
lalu candle berikutnya menutup bearish kuat menembus low doji. Apa bacaan paling tepat?
Opsi 0: Gravestone doji selalu berarti harga pasti turun jauh, langsung short besar
Opsi 1: Doji itu tidak ada artinya karena body-nya kecil
Opsi 2: Itu tanda pembeli lelah / keraguan di level penting, dan candle bearish berikutnya memberi konfirmasi awal — tetapi tetap butuh struktur/level lanjutan, bukan perintah entry otomatis  <-- JAWABAN (indeks 2)
Opsi 3: Gravestone doji berarti pembeli menang karena harga sempat naik tinggi
Penalaran: materi L17 — gravestone = sumbu atas panjang, close di bawah; setelah pergerakan
kuat di resistance bisa menandakan pembeli mulai lelah; doji bukan sinyal reversal pasti,
tunggu konfirmasi berupa candle berikutnya / perubahan struktur / penolakan level.
Opsi 0 mengklaim kepastian, opsi 1 mengabaikan sumbu, opsi 3 membalik makna sumbu atas.
Jawaban indeks 2 BENAR.
Paper only. Semua angka dihitung skrip ini dari klines publik Binance, bukan dikarang.""")
