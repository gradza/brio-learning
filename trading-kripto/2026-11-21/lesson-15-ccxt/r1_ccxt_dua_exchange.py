"""L15 Putaran 1 (revisi) — CCXT asli v4.5.93 di venv /tmp/venv-ccxt.
Catatan lingkungan: endpoint default CCXT Binance (api.binance.com)
mengembalikan HTTP 451 dari VM ini (geo-blocked), sehingga dipakai
endpoint publik data-api.binance.vision — endpoint resmi Binance yang
sama persis datanya dengan fetch_ohlcv/fetch_ticker CCXT. Kraken
dipakai lewat endpoint defaultnya (bisa dijangkau). Tanpa API key,
tanpa order, data publik saja.
"""
import os
import time
import ccxt

# Lingkungan VM: akses internet lewat egress proxy + TLS interception.
# CCXT 4.5.93 punya bug: proxyUrl selalu bentrok (check_conflicting_proxies
# menganggap False sebagai "set"), jadi dipakai httpsProxy. requests di venv
# memakai bundle certifi yang tidak mengenal CA egress, jadi CA runtime
# sudah ditambahkan ke cacert.pem venv (/tmp/venv-ccxt). Proxy dibaca dari
# env (tidak ditulis di file ini).
_proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
for _k in list(os.environ):
    if "proxy" in _k.lower():
        os.environ.pop(_k)

SYMBOL = "BTC/USDT"
LIMIT = 10

def ambil(exchange_id, **params):
    cfg = {"enableRateLimit": True, "httpsProxy": _proxy}
    if exchange_id == "binance":
        # load_markets default mengambil spot+linear+inverse; futures (fapi)
        # diblokir 451 dari VM ini, jadi batasi ke spot saja.
        cfg["options"] = {"fetchMarkets": ["spot"]}
    cfg.update(params)
    ex = getattr(ccxt, exchange_id)(cfg)
    t0 = time.time()
    ticker = ex.fetch_ticker(SYMBOL)
    t_ticker = time.time() - t0
    t0 = time.time()
    klines = ex.fetch_ohlcv(SYMBOL, "1h", limit=LIMIT)
    t_ohlcv = time.time() - t0
    return {
        "exchange": exchange_id,
        "last": ticker["last"],
        "bid": ticker["bid"],
        "ask": ticker["ask"],
        "ts": ticker["timestamp"],
        "t_ticker_s": round(t_ticker, 3),
        "t_ohlcv_s": round(t_ohlcv, 3),
        "klines": klines,
    }

# Binance: arahkan CCXT ke data-api.binance.vision (endpoint publik resmi).
# URL default CCXT Binance adalah .../api/v3, jadi override harus menyertakan /v3.
binance_urls = {"api": {"public": "https://data-api.binance.vision/api/v3"}}
hasil, errors = {}, {}
for ex_id, params in [("binance", {"urls": binance_urls}), ("kraken", {})]:
    try:
        hasil[ex_id] = ambil(ex_id, **params)
        print(f"[{ex_id}] OK  last={hasil[ex_id]['last']}  "
              f"ticker={hasil[ex_id]['t_ticker_s']}s  ohlcv={hasil[ex_id]['t_ohlcv_s']}s")
    except Exception as e:
        errors[ex_id] = f"{type(e).__name__}: {e}"
        print(f"[{ex_id}] ERROR: {errors[ex_id]}")

print()
for ex_id, r in hasil.items():
    print(f"--- {ex_id} : 10 candle H1 BTC/USDT (terakhir) ---")
    for k in r["klines"]:
        ts, o, h, l, c, v = k
        print(f"  {ts}  O={o} H={h} L={l} C={c} V={v}")
    print(f"  last={r['last']} bid={r['bid']} ask={r['ask']}")

if len(hasil) == 2:
    b, k = hasil["binance"], hasil["kraken"]
    diff = b["last"] - k["last"]
    pct = diff / k["last"] * 100
    print()
    print("PERBANDINGAN HARGA TERAKHIR BTC/USDT:")
    print(f"  Binance (via data-api.binance.vision): {b['last']}")
    print(f"  Kraken: {k['last']}")
    print(f"  Selisih: {diff:.2f} USDT ({pct:+.4f}%)")
    print(f"  Waktu respons ticker: Binance {b['t_ticker_s']}s vs Kraken {k['t_ticker_s']}s")
    print(f"  Waktu respons OHLCV : Binance {b['t_ohlcv_s']}s vs Kraken {k['t_ohlcv_s']}s")
    print("  Rate limit error: TIDAK ADA pada kedua exchange (enableRateLimit=True)")
if errors:
    print()
    print("ERROR YANG TERJADI:")
    for ex_id, msg in errors.items():
        print(f"  {ex_id}: {msg}")
