"""
L9 R1 — Candle Bullish vs Bearish dan Konteks Tren (paper, data nyata).
Sumber data: data/btcusdt_1h.json — klines publik Binance (data-api.binance.vision),
setara fetch_ohlcv CCXT; CCXT tidak terpasang di VM ini. Tanpa API key, tanpa order.
Format kline: [open_time_ms, open, high, low, close, volume, ...]
Metode:
 - 20 candle H1 terakhir (indeks 180-199 dari 200 candle, 2026-11-12 s.d. 2026-11-21 03:00 UTC).
 - Bullish jika close>open, bearish jika close<open, doji jika close==open.
 - Body = |close-open|; sumbu atas = high-max(open,close); sumbu bawah = min(open,close)-low;
   sumbu terpanjang = max(sum bu atas, sumbu bawah).
 - Konteks tren per candle: SMA20 (20 close terakhir s.d. candle itu) + perbandingan
   close vs close 10 candle sebelumnya. Uptrend jika close>SMA20 dan close>close[-10];
   downtrend jika close<SMA20 dan close<close[-10]; selain itu ranging/sideways.
   Searah = candle bullish di uptrend / bearish di downtrend; melawan = sebaliknya.
 - Konfirmasi candle berikutnya: arah candle sesudahnya (untuk candle terakhir: tidak ada data).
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
print(f"Close terakhir: ${candles[-1]['close']:,.2f}")
print()

last20 = candles[-20:]
# SMA20 per candle (butuh 20 close s.d. candle itu)
def sma20(idx):
    return sum(c["close"] for c in candles[idx - 19:idx + 1]) / 20

rows = []
for k, c in enumerate(last20):
    idx = len(candles) - 20 + k
    body = abs(c["close"] - c["open"])
    upper = c["high"] - max(c["open"], c["close"])
    lower = min(c["open"], c["close"]) - c["low"]
    longest = max(upper, lower)
    longest_name = "atas" if upper >= lower else "bawah"
    arah = "bullish" if c["close"] > c["open"] else ("bearish" if c["close"] < c["open"] else "doji (open=close)")
    s20 = sma20(idx)
    prev10 = candles[idx - 10]["close"]
    if c["close"] > s20 and c["close"] > prev10:
        tren = "uptrend"
    elif c["close"] < s20 and c["close"] < prev10:
        tren = "downtrend"
    else:
        tren = "ranging/sideways"
    if tren == "ranging/sideways":
        searah = "-"
    elif (arah == "bullish" and tren == "uptrend") or (arah == "bearish" and tren == "downtrend"):
        searah = "searah tren"
    else:
        searah = "melawan tren"
    nxt = candles[idx + 1] if idx + 1 < len(candles) else None
    if nxt is None:
        konf = "tidak ada candle berikutnya (candle terakhir data)"
    else:
        nxt_arah = "bullish" if nxt["close"] > nxt["open"] else ("bearish" if nxt["close"] < nxt["open"] else "doji")
        konf = f"candle berikut {nxt_arah} (close ${nxt['close']:,.2f}) -> {'MENGONFIRMASI arah' if nxt_arah == arah else 'TIDAK mengonfirmasi / membatalkan arah'}"
    rows.append({**c, "body": body, "upper": upper, "lower": lower, "longest": longest,
                 "longest_name": longest_name, "arah": arah, "tren": tren, "searah": searah,
                 "sma20": s20, "konf": konf, "idx": idx})
    print(f"{k+1:2d}. {c['t']:%Y-%m-%d %H:%M} UTC | O ${c['open']:,.2f} H ${c['high']:,.2f} "
          f"L ${c['low']:,.2f} C ${c['close']:,.2f} | {arah:8s} | body ${body:7.2f} | "
          f"sumbu atas ${upper:7.2f} bawah ${lower:7.2f} (terpanjang: {longest_name} ${longest:7.2f}) | "
          f"SMA20 ${s20:,.2f} | tren: {tren} | {searah}")
    print(f"     Konfirmasi: {konf}")

n_bull = sum(1 for r in rows if r["arah"] == "bullish")
n_bear = sum(1 for r in rows if r["arah"] == "bearish")
print()
print(f"RINGKASAN 20 candle terakhir: bullish {n_bull}, bearish {n_bear}, doji {20 - n_bull - n_bear}")
print(f"Rata-rata body: ${sum(r['body'] for r in rows)/20:,.2f} | "
      f"rata-rata sumbu terpanjang: ${sum(r['longest'] for r in rows)/20:,.2f}")
print(f"Body terbesar: ${max(r['body'] for r in rows):,.2f} | "
      f"sumbu terpanjang terbesar: ${max(r['longest'] for r in rows):,.2f}")
print()
print("=== 5 CANDLE TERBESAR (berdasarkan body) + KONTEKS TREN ===")
top5 = sorted(rows, key=lambda r: r["body"], reverse=True)[:5]
for i, r in enumerate(top5, 1):
    print(f"{i}. {r['t']:%Y-%m-%d %H:%M} UTC — {r['arah']}, body ${r['body']:,.2f}, "
          f"sumbu atas ${r['upper']:,.2f}, sumbu bawah ${r['lower']:,.2f}, "
          f"range ${r['high'] - r['low']:,.2f}, close ${r['close']:,.2f}, SMA20 ${r['sma20']:,.2f}")
    print(f"   Konteks tren: {r['tren']} ({r['searah']}). {r['konf']}.")
print()
print("CATATAN JUJUR: satu candle tidak pernah cukup untuk prediksi; klasifikasi tren di atas")
print("adalah proxy sederhana (SMA20 + close vs 10 candle lalu), bukan analisis tren lengkap.")
print("Semua angka di atas dihitung skrip ini dari klines publik Binance, bukan dikarang.")
