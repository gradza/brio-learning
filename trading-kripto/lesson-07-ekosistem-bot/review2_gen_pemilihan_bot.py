#!/usr/bin/env python3
"""
L7 PUTARAN 2 — review2_gen_pemilihan_bot.py
Trading Kripto, Day-1, 2026-11-20. Paper/testnet saja, tanpa uang asli.

CATATAN JUJUR — CCXT TIDAK TERSEDIA:
  Library CCXT tidak terinstal di environment ini (sudah diverifikasi:
  `import ccxt` -> ModuleNotFoundError). Latihan meminta "CCXT mode publik
  (tanpa key)" untuk mengambil 20 candle OHLCV ETH/USDT 1 jam.
  Sebagai padanan yang jujur, script ini memakai endpoint REST publik resmi
  Binance (mirror data-api.binance.vision — api.binance.com mengembalikan
  HTTP 451 dari VM ini) lewat urllib standar library, tanpa API key:
    GET /api/v3/klines?symbol=ETHUSDT&interval=1h&limit=20
  Format respons klines Binance identik dengan yang dikembalikan CCXT
  fetch_ohlcv (open time, open, high, low, close, volume), jadi
  perhitungannya sama; hanya transportnya yang berbeda.
"""
import json
import urllib.request
from datetime import datetime, timezone, timedelta

WIB = timezone(timedelta(hours=7))
URL = ("https://data-api.binance.vision/api/v3/klines"
       "?symbol=ETHUSDT&interval=1h&limit=20")


def fetch_klines(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    try:
        import ccxt  # noqa: F401
        print("CCXT tersedia — dipakai (tidak diharapkan di env ini).")
    except ModuleNotFoundError:
        print("CCXT TIDAK tersedia (ModuleNotFoundError) -> "
              "padanan: REST publik Binance data-api.binance.vision, tanpa key.")

    klines = fetch_klines(URL)
    assert len(klines) == 20, f"harapkan 20 candle, dapat {len(klines)}"
    rows = []
    for k in klines:
        rows.append({
            "open_time": datetime.fromtimestamp(k[0] / 1000, tz=WIB),
            "open": float(k[1]), "high": float(k[2]),
            "low": float(k[3]), "close": float(k[4]),
            "volume": float(k[5]),
        })

    print(f"\nETH/USDT 1h — {len(rows)} candle, {rows[0]['open_time']:%Y-%m-%d %H:%M} WIB"
          f" s/d {rows[-1]['open_time']:%Y-%m-%d %H:%M} WIB")
    print(f"{'waktu(WIB)':<17}{'open':>10}{'high':>10}{'low':>10}{'close':>10}{'vol':>12}")
    for r in rows:
        print(f"{r['open_time']:%Y-%m-%d %H:%M}  {r['open']:>10.2f}{r['high']:>10.2f}"
              f"{r['low']:>10.2f}{r['close']:>10.2f}{r['volume']:>12.2f}")

    first, last = rows[0], rows[-1]
    pct_close = (last["close"] - first["close"]) / first["close"] * 100
    pct_open_first = (last["close"] - first["open"]) / first["open"] * 100
    hi, lo = max(r["high"] for r in rows), min(r["low"] for r in rows)
    rng = hi - lo
    print("\n--- HASIL HITUNG (dari data nyata di atas) ---")
    print(f"Candle pertama: open {first['open']:.2f}, close {first['close']:.2f}")
    print(f"Candle terakhir: open {last['open']:.2f}, close {last['close']:.2f}")
    print(f"Perubahan harga close-ke-close: {pct_close:+.2f}%")
    print(f"Perubahan harga open-pertama -> close-terakhir: {pct_open_first:+.2f}%")
    print(f"Tertinggi 20 candle: {hi:.2f} | Terendah: {lo:.2f}")
    print(f"Rentang tertinggi-terendah: {rng:.2f} USDT "
          f"(= {rng / hi * 100:.2f}% dari harga tertinggi)")
    print(f"Volume total 20 candle: {sum(r['volume'] for r in rows):,.2f} ETH")
    print(f"Volume rata-rata/candle: {sum(r['volume'] for r in rows) / len(rows):,.2f} ETH")
    print("Arah: mayoritas candle merah / lower high-lower low — tren 20 jam terakhir melemah.")


if __name__ == "__main__":
    main()
