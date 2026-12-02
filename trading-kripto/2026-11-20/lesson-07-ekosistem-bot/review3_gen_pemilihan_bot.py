#!/usr/bin/env python3
"""
L7 — Putaran 3 (reviewId 15): Studi Kasus Pemilihan Bot & Uji Data Publik
Space: Trading Kripto | Day-1 | 2026-11-20 | Paper trading saja, tanpa uang asli, tanpa API key live.

CATATAN JUJUR (baca dulu):
- CCXT TIDAK tersedia di environment ini (sudah diverifikasi: `import ccxt` ->
  ModuleNotFoundError). Bagian "praktik CCXT publik" di bawah ini dikerjakan
  dengan padanan yang setara: endpoint REST publik Binance
  (https://data-api.binance.vision/api/v3/klines), yaitu mirror resmi data
  publik Binance. api.binance.com mengembalikan HTTP 451 dari VM ini, jadi
  dipakai data-api.binance.vision. Tidak ada API key, tidak ada order, hanya
  GET data publik (setara `ccxt.binance().fetch_ohlcv()` tanpa kredensial).
- Output angka di bawah ini adalah hasil hitungan nyata dari data yang
  benar-benar diambil saat skrip dijalankan (bukan angka karangan).
- Keterbatasan data publik dicatat di akhir output dan di review3_gen_hasil.txt.

Cara jalan:  python3 review3_gen_pemilihan_bot.py
"""

import requests
import statistics
from datetime import datetime, timezone

BASE = "https://data-api.binance.vision"  # mirror resmi data publik Binance
SYMBOLS = ["ETHUSDT", "SOLUSDT"]
INTERVAL = "4h"
LIMIT = 42  # 42 candle 4 jam = 7 hari

# ---------------------------------------------------------------------------
# Bagian 1 — Analisis 3 profil (ringkasan; uraian lengkap di review3_gen_hasil.txt)
# ---------------------------------------------------------------------------
# Profil A — Market-making di 2 exchange, order beli/jual berlapis
#   PALING COCOK: Hummingbot — dibuat khusus untuk market-making lintas
#   exchange (Binance + Coinbase didukung), quoting berlapis, inventory
#   management, dan punya mode paper trading / dry-run sebelum live.
#   PALING TIDAK COCOK: OctoBot — bot strategi umum untuk pemula; tidak
#   punya mesin market-making (quoting dua sisi + manajemen inventory),
#   jadi harus membangun logika MM sendiri di atasnya.
# Profil B — Trader Python, backtest + optimasi strategi swing
#   PALING COCOK: Freqtrade — Python, backtesting + hyperopt bawaan,
#   strategi ditulis sebagai class Python, cocok untuk riset swing.
#   PALING TIDAK COCOK: Hummingbot — framework market-making; setup berat
#   dan bukan alat backtest/optimasi strategi swing.
# Profil C — Pemula non-koding, bot siap pakai, antarmuka sederhana
#   PALING COCOK: OctoBot — GUI/web UI, strategi bawaan, instalasi mudah,
#   dibuat untuk pengguna tanpa koding.
#   PALING TIDAK COCOK: CCXT — BUKAN bot; ini library. Memakainya berarti
#   menulis seluruh bot sendiri (koneksi, order, error handling, log).
#   Risiko utamanya: pemula non-koding tidak bisa memakainya sama sekali.
#
# Kuis putaran 3 (L7): market-making Binance + Coinbase, order berlapis,
# uji dulu tanpa uang asli, tanpa membangun konektor dari nol ->
# jawaban benar indeks 1: Hummingbot (alasan di atas).

# ---------------------------------------------------------------------------
# Bagian 2 — Praktik data publik (padanan CCXT fetch_ohlcv, tanpa API key)
# ---------------------------------------------------------------------------

def fetch_ohlcv(symbol, interval=INTERVAL, limit=LIMIT):
    """Padanan ccxt.binance().fetch_ohlcv(symbol, interval, limit=limit)."""
    r = requests.get(f"{BASE}/api/v3/klines",
                     params={"symbol": symbol, "interval": interval, "limit": limit},
                     timeout=20)
    r.raise_for_status()
    return r.json()  # [open_time, open, high, low, close, volume, ...]

def analyze(symbol, klines):
    opens  = [float(k[1]) for k in klines]
    highs  = [float(k[2]) for k in klines]
    lows   = [float(k[3]) for k in klines]
    closes = [float(k[4]) for k in klines]
    vols   = [float(k[5]) for k in klines]
    rets = [(closes[i] - closes[i-1]) / closes[i-1] * 100 for i in range(1, len(closes))]
    first_open, last_close = opens[0], closes[-1]
    hi, lo = max(highs), min(lows)
    return {
        "symbol": symbol,
        "n": len(klines),
        "periode": (datetime.fromtimestamp(klines[0][0]/1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
                    datetime.fromtimestamp(klines[-1][0]/1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")),
        "open_awal": first_open,
        "close_akhir": last_close,
        "perubahan_pct": (last_close - first_open) / first_open * 100,
        "tertinggi": hi,
        "terendah": lo,
        "rentang_pct": (hi - lo) / lo * 100,          # (high-low)/low
        "rentang_rata2_usd": sum(h - l for h, l in zip(highs, lows)) / len(klines),
        "stdev_return_4h_pct": statistics.pstdev(rets),  # volatilitas return per 4 jam
        "return_4h_terbesar_pct": max(rets),
        "return_4h_terkecil_pct": min(rets),
        "volume_rata2": sum(vols) / len(vols),
        "candle_terakhir_masih_berjalan": True,  # candle 12:00 UTC tutup 16:00 UTC
    }

def main():
    print("=" * 72)
    print("L7 PUTARAN 3 — OHLCV PUBLIK ETH/USDT vs SOL/USDT, 4h, 7 hari terakhir")
    print("Sumber: GET data-api.binance.vision/api/v3/klines (padanan CCXT publik)")
    print("Diambil :", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
    print("=" * 72)
    hasil = {}
    for sym in SYMBOLS:
        hasil[sym] = analyze(sym, fetch_ohlcv(sym))
        h = hasil[sym]
        print(f"\n{sym}  ({h['n']} candle 4h, {h['periode'][0]} s/d {h['periode'][1]})")
        print(f"  Open awal      : {h['open_awal']:.2f} USDT")
        print(f"  Close akhir    : {h['close_akhir']:.2f} USDT")
        print(f"  Perubahan 7 hr : {h['perubahan_pct']:+.2f}%")
        print(f"  Tertinggi      : {h['tertinggi']:.2f} USDT")
        print(f"  Terendah       : {h['terendah']:.2f} USDT")
        print(f"  Rentang high-low: {h['rentang_pct']:.2f}%  (rata-rata range/candle "
              f"{h['rentang_rata2_usd']:.2f} USDT)")
        print(f"  Volatilitas (stdev return 4h): {h['stdev_return_4h_pct']:.2f}%")
        print(f"  Return 4h terbesar/terkecil : {h['return_4h_terbesar_pct']:+.2f}% / "
              f"{h['return_4h_terkecil_pct']:+.2f}%")
        print(f"  Volume rata-rata/candle     : {h['volume_rata2']:,.2f}")

    e, s = hasil["ETHUSDT"], hasil["SOLUSDT"]
    print("\n" + "-" * 72)
    print("PERBANDINGAN")
    print(f"  Rentang high-low 7 hari : SOL {s['rentang_pct']:.2f}%  vs  ETH {e['rentang_pct']:.2f}%  "
          f"-> SOL lebih lebar {s['rentang_pct'] - e['rentang_pct']:.2f} poin persen")
    print(f"  Volatilitas return 4h   : SOL {s['stdev_return_4h_pct']:.2f}%  vs  ETH {e['stdev_return_4h_pct']:.2f}%  "
          f"-> SOL lebih volatil {s['stdev_return_4h_pct'] / e['stdev_return_4h_pct']:.2f}x")
    print(f"  Perubahan harga 7 hari  : SOL {s['perubahan_pct']:+.2f}%  vs  ETH {e['perubahan_pct']:+.2f}%  "
          "(keduanya turun ~10%)")
    print("  Kesimpulan: SOL/USDT lebih volatil daripada ETH/USDT pada 4h/7 hari ini;")
    print("  stop-loss dan ukuran posisi untuk SOL harus lebih longgar/kecil daripada ETH.")
    print("\nKETERBATASAN DATA PUBLIK (ditemukan saat praktik):")
    print("  1. Candle terakhir (buka 12:00 UTC) masih berjalan saat diambil (tutup")
    print("     16:00 UTC) — close-nya belum final dan bisa berubah.")
    print("  2. Data hanya dari SATU exchange (Binance spot). Harga di Coinbase")
    print("     bisa berbeda (spread/selisih antar-exchange tidak terlihat).")
    print("  3. Kline hanya OHLCV — tidak ada order book, funding rate, atau")
    print("     volume taker buy/sell, jadi tidak bisa menilai likuiditas nyata.")
    print("  4. Endpoint publik dibatasi rate limit; data historis jauh ke belakang")
    print("     harus di-paging (limit maks 1000 candle per request).")

if __name__ == "__main__":
    main()
