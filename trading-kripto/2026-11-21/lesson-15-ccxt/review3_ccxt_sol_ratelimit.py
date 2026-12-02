"""L15 Putaran 3 — CCXT (v4.5.93, venv /tmp/venv-ccxt), VARIASI BARU vs R1/R2:
R1 = BTC/USDT H1 ticker+OHLCV. R2 = ETH/USDT + order book.
R3 = SOL/USDT, ticker + 10 candle M15 + UJI RATE LIMIT (5x fetch_ticker
berurutan, catat jeda antar panggilan) + hitung jumlah market spot Binance.
Dua exchange: Binance (via data-api.binance.vision) dan Kraken.
Hanya data publik, tanpa API key, tanpa order.
"""
import os
import time
import ccxt

_proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
for _k in list(os.environ):
    if "proxy" in _k.lower():
        os.environ.pop(_k)

SYMBOL = "SOL/USDT"

def buat(exchange_id, **params):
    cfg = {"enableRateLimit": True, "httpsProxy": _proxy}
    if exchange_id == "binance":
        cfg["options"] = {"fetchMarkets": ["spot"]}
    cfg.update(params)
    return getattr(ccxt, exchange_id)(cfg)

hasil, errors = {}, {}
for ex_id, params in [("binance", {"urls": {"api": {"public": "https://data-api.binance.vision/api/v3"}}}),
                      ("kraken", {})]:
    try:
        ex = buat(ex_id, **params)
        t0 = time.time()
        ticker = ex.fetch_ticker(SYMBOL)
        t_ticker = time.time() - t0
        t0 = time.time()
        klines = ex.fetch_ohlcv(SYMBOL, "15m", limit=10)
        t_ohlcv = time.time() - t0
        # Uji rate limit: 5x fetch_ticker berurutan, catat waktu tiap panggilan
        stamps = []
        for _ in range(5):
            s = time.time()
            ex.fetch_ticker(SYMBOL)
            stamps.append(round(time.time() - s, 3))
        n_markets = len(ex.markets) if getattr(ex, "markets", None) else None
        hasil[ex_id] = {"last": ticker["last"], "bid": ticker["bid"],
                        "ask": ticker["ask"], "t_ticker_s": round(t_ticker, 3),
                        "t_ohlcv_s": round(t_ohlcv, 3), "klines": klines,
                        "rate_stamps": stamps, "n_markets": n_markets}
        r = hasil[ex_id]
        print(f"[{ex_id}] OK last={r['last']} ticker={r['t_ticker_s']}s "
              f"ohlcv={r['t_ohlcv_s']}s markets={r['n_markets']}")
    except Exception as e:
        errors[ex_id] = f"{type(e).__name__}: {e}"
        print(f"[{ex_id}] ERROR: {errors[ex_id]}")

print()
for ex_id, r in hasil.items():
    print(f"--- {ex_id} : 10 candle M15 SOL/USDT (terakhir) ---")
    for k in r["klines"]:
        ts, o, h, l, c, v = k
        print(f"  {ts} O={o} H={h} L={l} C={c} V={v}")
    print(f"  last={r['last']} bid={r['bid']} ask={r['ask']}")
    print(f"  Uji rate limit (5x fetch_ticker, detik per panggilan): {r['rate_stamps']}")
    print(f"  Jumlah market spot yang dimuat: {r['n_markets']}")

if len(hasil) == 2:
    b, k = hasil["binance"], hasil["kraken"]
    diff = b["last"] - k["last"]
    print()
    print("PERBANDINGAN HARGA TERAKHIR SOL/USDT:")
    print(f"  Binance: {b['last']}  |  Kraken: {k['last']}")
    print(f"  Selisih: {diff:.2f} USDT ({diff / k['last'] * 100:+.4f}%)")
    print(f"  Waktu respons ticker: Binance {b['t_ticker_s']}s vs Kraken {k['t_ticker_s']}s")
    print(f"  Waktu respons OHLCV M15: Binance {b['t_ohlcv_s']}s vs Kraken {k['t_ohlcv_s']}s")
    print(f"  Rate limit error: TIDAK ADA (enableRateLimit=True; jeda antar panggilan: "
          f"Binance {b['rate_stamps']}, Kraken {k['rate_stamps']})")
if errors:
    print()
    print("ERROR YANG TERJADI:")
    for ex_id, msg in errors.items():
        print(f"  {ex_id}: {msg}")
