"""Cek keadaan indikator live SOL/USDT 1h untuk strategi putaran 3
(StrategiEMARSI50_SOL: entry saat EMA12 cross-up & close > EMA50 &
RSI14 < 65; exit saat RSI > 75 atau EMA12 cross-down).
Mengambil klines langsung dari data-api.binance.vision via requests
dengan CA bundle gabungan (cara yang sama seperti unduhan data di
driver) — CCXT sync di venv ini gagal verifikasi sertifikat egress
proxy (self-signed), jadi tidak dipakai di sini.
Pendukung observasi dry-run putaran 3 (reviewId 48)."""
import os

import certifi
import requests

_ca_runtime = os.environ.get("SSL_CERT_FILE") or "/run/hatch/egress-tls/ca-bundle.pem"
_ca_combined = "/tmp/ca-combined.pem"
if not os.path.exists(_ca_combined):
    with open(_ca_combined, "wb") as _f:
        _f.write(open(certifi.where(), "rb").read())
        _f.write(open(_ca_runtime, "rb").read())

proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
r = requests.get(
    "https://data-api.binance.vision/api/v3/klines",
    params={"symbol": "SOLUSDT", "interval": "1h", "limit": 60},
    proxies={"https": proxy}, verify=_ca_combined, timeout=60,
)
r.raise_for_status()
kl = r.json()
closes = [float(k[4]) for k in kl]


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
        gains.append(max(d, 0.0))
        losses.append(max(-d, 0.0))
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


e12 = ema(closes, 12)
e26 = ema(closes, 26)
e50 = ema(closes, 50)
r14 = rsi(closes, 14)
n = len(closes)
ema12 = [None] * 11 + e12
ema26 = [None] * 25 + e26
ema50 = [None] * 49 + e50
rsi14 = [None] * 15 + r14
i = n - 1
j = n - 2
cross_up = ema12[i] > ema26[i] and ema12[j] <= ema26[j]
cross_down = ema12[i] < ema26[i] and ema12[j] >= ema26[j]
print(f"candle terakhir (belum tutup): ts={kl[i][0]} close={closes[i]:.2f}")
print(f"EMA12={ema12[i]:.2f}  EMA26={ema26[i]:.2f}  EMA50={ema50[i]:.2f}  RSI14={rsi14[i]:.1f}")
print(f"close > EMA50: {closes[i] > ema50[i]}")
print(f"cross_up={cross_up}  cross_down={cross_down}")
print(f"enter_long (cross_up & close>EMA50 & RSI<65): "
      f"{bool(cross_up and closes[i] > ema50[i] and rsi14[i] < 65)}")
print(f"exit_long  (cross_down | RSI>75): {bool(cross_down or rsi14[i] > 75)}")
print("5 candle terakhir (close, ema12, ema26, ema50, rsi14):")
for t in range(n - 5, n):
    print(f"  {kl[t][0]}  C={closes[t]:.2f}  EMA12={ema12[t]:.2f}  "
          f"EMA26={ema26[t]:.2f}  EMA50={ema50[t]:.2f}  RSI14={rsi14[t]:.1f}")
