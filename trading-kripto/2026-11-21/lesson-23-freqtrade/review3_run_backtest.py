"""L23 Putaran 3 — Backtest Freqtrade ASLI, VARIASI BARU vs R1/R2:
R1 = BTC/USDT H4 (ROI 5%, SL -10%). R2 = ETH/USDT H4 (ROI 5%, SL -10%).
R3 = SOL/USDT H4 (200 candle, data lokal solusdt_4h.json) + UJI SENSITIVITAS
PARAMETER: minimal_roi 10% ({"0": 0.10}) dan stoploss -5% (bukan 5%/-10%).
Tujuannya melihat apakah ROI lebih besar + SL lebih ketat mengubah hasil.
Config runtime ditulis ke /tmp (proxy dari env), bukan ke workspace.
"""
import json
import os
import subprocess
import sys

import certifi

BASE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(BASE, "freqtrade", "config.json")
TMP_CFG = "/tmp/ft-config-r3.json"

proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
_ca_runtime = os.environ.get("SSL_CERT_FILE") or "/run/hatch/egress-tls/ca-bundle.pem"
_ca_combined = "/tmp/ca-combined.pem"
if not os.path.exists(_ca_combined):
    with open(_ca_combined, "wb") as _f:
        _f.write(open(certifi.where(), "rb").read())
        _f.write(open(_ca_runtime, "rb").read())

cfg = json.load(open(CFG))
cfg["exchange"]["pair_whitelist"] = ["SOL/USDT"]
cfg["minimal_roi"] = {"0": 0.10}
cfg["stoploss"] = -0.05
cfg["exchange"]["ccxt_sync_config"] = {
    "enableRateLimit": True, "httpsProxy": proxy,
    "options": {"fetchMarkets": ["spot"]},
    "urls": {"api": {"public": "https://data-api.binance.vision/api/v3"}},
}
cfg["exchange"]["ccxt_async_config"] = {
    "enableRateLimit": True, "aiohttp_proxy": proxy, "cafile": _ca_combined,
    "options": {"fetchMarkets": ["spot"]},
    "urls": {"api": {"public": "https://data-api.binance.vision/api/v3"}},
}
json.dump(cfg, open(TMP_CFG, "w"))

cmd = [
    "/home/hatch/.venv-ft/bin/freqtrade", "backtesting",
    "--config", TMP_CFG,
    "--userdir", os.path.join(BASE, "freqtrade", "user_data"),
    "--strategy", "ContohStrategiEMA",
    "--timerange", "20261018-20261121",
    "--export", "trades",
    "--export-filename", "r3_backtest_trades",
]
r = subprocess.run(cmd, capture_output=True, text=True)
sys.stdout.write(r.stdout)
sys.stderr.write(r.stderr)
print("EXIT CODE:", r.returncode)
