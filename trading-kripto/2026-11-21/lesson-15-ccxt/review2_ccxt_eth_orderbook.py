"""L15 Putaran 2 — CCXT (v4.5.93, venv /tmp/venv-ccxt), VARIASI BARU vs R1:
R1 = BTC/USDT, ticker + 10 candle H1.
R2 = ETH/USDT, ticker + ORDER BOOK (top 5 bid/ask) + 10 candle H1.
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

SYMBOL = "ETH/USDT"
LIMIT = 10

def ambil(exchange_id, **params):
    cfg = {"enableRateLimit": True, "httpsProxy": _proxy}
    if exchange_id == "binance":
        cfg["options"] = {"fetchMarkets": ["spot"]}
    cfg.update(params)
    ex = getattr(ccxt, exchange_id)(cfg)
    t0 = time.time()
    ticker = ex.fetch_ticker(SYMBOL)
    t_ticker = time.time() - t0
    t0 = time.time()
    book = ex.fetch_order_book(SYMBOL, limit=5)
    t_book = time.time() - t0
    t0 = time.time()
    klines = ex.fetch_ohlcv(SYMBOL, "1h", limit=LIMIT)
    t_ohlcv = time.time() - t0
    return {
        "exchange": exchange_id, "last": ticker["last"],
        "bid": ticker["bid"], "ask": ticker["ask"],
        "t_ticker_s": round(t_ticker, 3), "t_book_s": round(t_book, 3),
        "t_ohlcv_s": round(t_ohlcv, 3), "book": book, "klines": klines,
    }

hasil, errors = {}, {}
for ex_id, params in [("binance", {"urls": {"api": {"public": "https://data-api.binance.vision/api/v3"}}}),
                      ("kraken", {})]:
    try:
        hasil[ex_id] = ambil(ex_id, **params)
        r = hasil[ex_id]
        print(f"[{ex_id}] OK last={r['last']} bid={r['bid']} ask={r['ask']} "
              f"ticker={r['t_ticker_s']}s book={r['t_book_s']}s ohlcv={r['t_ohlcv_s']}s")
    except Exception as e:
        errors[ex_id] = f"{type(e).__name__}: {e}"
        print(f"[{ex_id}] ERROR: {errors[ex_id]}")

print()
for ex_id, r in hasil.items():
    print(f"--- {ex_id} : order book ETH/USDT (top 5) ---")
    print(f"  bids: {r['book']['bids'][:5]}")
    print(f"  asks: {r['book']['asks'][:5]}")
    spread = r["ask"] - r["bid"]
    print(f"  spread: {spread:.2f} USDT ({spread / r['last'] * 100:.4f}%)")
    print(f"--- {ex_id} : 10 candle H1 ETH/USDT (terakhir) ---")
    for k in r["klines"]:
        ts, o, h, l, c, v = k
        print(f"  {ts} O={o} H={h} L={l} C={c} V={v}")

if len(hasil) == 2:
    b, k = hasil["binance"], hasil["kraken"]
    diff = b["last"] - k["last"]
    print()
    print("PERBANDINGAN HARGA TERAKHIR ETH/USDT:")
    print(f"  Binance: {b['last']}  |  Kraken: {k['last']}")
    print(f"  Selisih: {diff:.2f} USDT ({diff / k['last'] * 100:+.4f}%)")
    print(f"  Spread Binance: {b['ask'] - b['bid']:.2f} vs Kraken: {k['ask'] - k['bid']:.2f} USDT")
    print(f"  Waktu respons ticker: Binance {b['t_ticker_s']}s vs Kraken {k['t_ticker_s']}s")
    print(f"  Waktu respons order book: Binance {b['t_book_s']}s vs Kraken {k['t_book_s']}s")
    print(f"  Waktu respons OHLCV: Binance {b['t_ohlcv_s']}s vs Kraken {k['t_ohlcv_s']}s")
    print("  Rate limit error: TIDAK ADA pada kedua exchange (enableRateLimit=True)")
if errors:
    print()
    print("ERROR YANG TERJADI:")
    for ex_id, msg in errors.items():
        print(f"  {ex_id}: {msg}")
