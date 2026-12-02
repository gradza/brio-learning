"""
L9 PUTARAN 2 (review) — Candle Bullish vs Bearish dan Konteks Tren.
Variasi BERBEDA dari putaran 1: aset BERBEDA (ETH/USDT, bukan BTC) pada H1,
20 candle terakhir. Metode sama seperti R1 (dinyatakan ulang agar file mandiri):
body=|close-open|; sumbu atas=high-max(open,close); sumbu bawah=min(open,close)-low;
tren via SMA20 + close vs close 10 candle lalu (uptrend/downtrend/ranging);
searah = bullish di uptrend / bearish di downtrend; konfirmasi = arah candle berikut.
Data: data/ethusdt_1h.json — klines publik Binance, setara fetch_ohlcv CCXT
(CCXT tidak terpasang di VM). Paper only, tanpa API key/order.
CATATAN: generateReviewRound Space TIDAK bisa dipanggil dari subagent ini
(tool artifact.invoke_action tidak tersedia — namespace artifact hanya berisi
restore/share/unshare), jadi latihan & kuis putaran 2 ini disusun sendiri dari
materi L9 (bukan dari server Space). reviewId server: TIDAK ADA.
"""
import json
from datetime import datetime, timezone

BASE = "/home/hatch/workspace/brio-belajar/trading-kripto/2026-11-21"
with open(f"{BASE}/data/ethusdt_1h.json") as f:
    raw = json.load(f)
candles = [{"t": datetime.fromtimestamp(r[0] / 1000, tz=timezone.utc),
            "open": float(r[1]), "high": float(r[2]), "low": float(r[3]),
            "close": float(r[4]), "volume": float(r[5])} for r in raw]
print(f"Total candle ETH/USDT H1: {len(candles)}")
print(f"Rentang: {candles[0]['t']} s.d. {candles[-1]['t']} (UTC)")
print(f"Close terakhir: ${candles[-1]['close']:,.2f}\n")

def sma20(idx):
    return sum(c["close"] for c in candles[idx - 19:idx + 1]) / 20

last20 = candles[-20:]
rows = []
for k, c in enumerate(last20):
    idx = len(candles) - 20 + k
    body = abs(c["close"] - c["open"])
    upper = c["high"] - max(c["open"], c["close"])
    lower = min(c["open"], c["close"]) - c["low"]
    longest = max(upper, lower)
    lname = "atas" if upper >= lower else "bawah"
    arah = "bullish" if c["close"] > c["open"] else ("bearish" if c["close"] < c["open"] else "doji")
    s20 = sma20(idx)
    prev10 = candles[idx - 10]["close"]
    tren = ("uptrend" if c["close"] > s20 and c["close"] > prev10 else
            "downtrend" if c["close"] < s20 and c["close"] < prev10 else "ranging/sideways")
    searah = ("-" if tren == "ranging/sideways" else
              "searah tren" if (arah == "bullish" and tren == "uptrend") or (arah == "bearish" and tren == "downtrend")
              else "melawan tren")
    nxt = candles[idx + 1] if idx + 1 < len(candles) else None
    if nxt is None:
        konf = "tidak ada candle berikutnya (candle terakhir data)"
    else:
        na = "bullish" if nxt["close"] > nxt["open"] else ("bearish" if nxt["close"] < nxt["open"] else "doji")
        konf = (f"candle berikut {na} (close ${nxt['close']:,.2f}) -> "
                f"{'MENGONFIRMASI arah' if na == arah else 'TIDAK mengonfirmasi / membatalkan arah'}")
    rows.append({**c, "body": body, "upper": upper, "lower": lower, "longest": longest,
                 "lname": lname, "arah": arah, "tren": tren, "searah": searah, "sma20": s20, "konf": konf})
    print(f"{k+1:2d}. {c['t']:%Y-%m-%d %H:%M} UTC | O ${c['open']:,.2f} H ${c['high']:,.2f} "
          f"L ${c['low']:,.2f} C ${c['close']:,.2f} | {arah:8s} | body ${body:6.2f} | "
          f"sumbu atas ${upper:6.2f} bawah ${lower:6.2f} (terpanjang: {lname} ${longest:6.2f}) | "
          f"SMA20 ${s20:,.2f} | tren: {tren} | {searah}")
    print(f"     Konfirmasi: {konf}")

nb = sum(1 for r in rows if r["arah"] == "bullish")
nd = sum(1 for r in rows if r["arah"] == "bearish")
print(f"\nRINGKASAN 20 candle ETH H1 terakhir: bullish {nb}, bearish {nd}, doji {20-nb-nd}")
print(f"Rata-rata body: ${sum(r['body'] for r in rows)/20:,.2f} | "
      f"rata-rata sumbu terpanjang: ${sum(r['longest'] for r in rows)/20:,.2f}")
print("\n=== 5 CANDLE TERBESAR (body) + KONTEKS TREN ===")
for i, r in enumerate(sorted(rows, key=lambda r: r["body"], reverse=True)[:5], 1):
    print(f"{i}. {r['t']:%Y-%m-%d %H:%M} UTC — {r['arah']}, body ${r['body']:,.2f}, "
          f"sumbu atas ${r['upper']:,.2f}, bawah ${r['lower']:,.2f}, range ${r['high']-r['low']:,.2f}, "
          f"close ${r['close']:,.2f}, SMA20 ${r['sma20']:,.2f}")
    print(f"   Konteks tren: {r['tren']} ({r['searah']}). {r['konf']}.")
print("""
=== KUIS PUTARAN 2 (disusun dari materi L9; BUKAN kuis server Space) ===
Pertanyaan: Candle bearish besar muncul di tengah uptrend kuat, tepat setelah higher high,
tanpa menembus support / higher low terakhir. Interpretasi paling hati-hati adalah?
Opsi 0: Pasti reversal turun, langsung short
Opsi 1: Candle merah selalu berarti tren naik sudah berakhir
Opsi 2: Hanya satu candle; kemungkinan koreksi/pullback dalam uptrend — tunggu konfirmasi dan lihat apakah HL bertahan  <-- JAWABAN (indeks 2)
Opsi 3: Abaikan saja, candle bearish tidak pernah berarti apa-apa
Penalaran: materi L9 — candle bearish di dalam uptrend bisa hanya koreksi; satu candle tidak
cukup untuk prediksi; baca body/sumbu/posisi + konteks tren + konfirmasi candle berikutnya.
Opsi 0/1 mengklaim kepastian yang materi tolak; opsi 3 mengabaikan informasi candle.
Jawaban indeks 2 BENAR.
Paper only. Semua angka dihitung skrip ini dari klines publik Binance, bukan dikarang.""")
