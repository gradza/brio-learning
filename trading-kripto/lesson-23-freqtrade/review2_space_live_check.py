"""Cek keadaan indikator live SOL/USDT 1h (pendukung observasi dry-run).
Python polos (tanpa pandas) + CCXT asli di /tmp/venv-ccxt."""
import os
import ccxt

_proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
for _k in list(os.environ):
    if "proxy" in _k.lower():
        os.environ.pop(_k)

ex = ccxt.binance({
    "enableRateLimit": True, "httpsProxy": _proxy,
    "options": {"fetchMarkets": ["spot"]},
    "urls": {"api": {"public": "https://data-api.binance.vision/api/v3"}},
})
kl = ex.fetch_ohlcv("SOL/USDT", "1h", limit=60)
closes = [k[4] for k in kl]

def ema(vals, period):
    k = 2 / (period + 1)
    out = [sum(vals[:period]) / period]
    for v in vals[period:]:
        out.append(v * k + out[-1] * (1 - k))
    return out

def rsi(vals, period=14):
    gains, losses = [], []
    for i in range(1, len(vals)):
        d = vals[i] - vals[i - 1]
        gains.append(max(d, 0.0)); losses.append(max(-d, 0.0))
    avg_g = sum(gains[:period]) / period
    avg_l = sum(losses[:period]) / period
    out = []
    for i in range(period, len(gains)):
        if i > period:
            avg_g = (avg_g * (period - 1) + gains[i]) / period
            avg_l = (avg_l * (period - 1) + losses[i]) / period
        rs = avg_g / avg_l if avg_l else float("inf")
        out.append(100 - 100 / (1 + rs))
    return out

e12 = ema(closes, 12); e26 = ema(closes, 26); r14 = rsi(closes, 14)
# samakan panjang: ema mulai di indeks 11/25, rsi di indeks 14
n = len(closes)
ema12 = [None] * 11 + e12
ema26 = [None] * 25 + e26
rsi14 = [None] * 15 + r14
i = n - 1; j = n - 2
cross_up = ema12[i] > ema26[i] and ema12[j] <= ema26[j]
cross_down = ema12[i] < ema26[i] and ema12[j] >= ema26[j]
print(f"candle terakhir (belum tutup): ts={kl[i][0]} close={closes[i]:.2f}")
print(f"EMA12={ema12[i]:.2f}  EMA26={ema26[i]:.2f}  RSI14={rsi14[i]:.1f}")
print(f"cross_up={cross_up}  cross_down={cross_down}")
print(f"enter_long (cross_up & RSI<65): {bool(cross_up and rsi14[i] < 65)}")
print(f"exit_long  (cross_down | RSI>70): {bool(cross_down or rsi14[i] > 70)}")
print("5 candle terakhir (close, ema12, ema26, rsi14):")
for t in range(n - 5, n):
    print(f"  {kl[t][0]}  C={closes[t]:.2f}  EMA12={ema12[t]:.2f}  EMA26={ema26[t]:.2f}  RSI14={rsi14[t]:.1f}")
