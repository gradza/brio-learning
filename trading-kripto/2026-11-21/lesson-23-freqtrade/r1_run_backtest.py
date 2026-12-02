"""Wrapper L23 R1: jalankan Freqtrade backtesting ASLI dengan config runtime.

Alasan wrapper: Freqtrade perlu memuat markets dari Binance, tapi
api.binance.com mengembalikan HTTP 451 dari VM ini. Solusinya: arahkan
CCXT ke data-api.binance.vision (endpoint publik resmi, data identik)
dan lewatkan egress proxy + CA runtime dari environment.
Nilai proxy (berisi kredensial egress) HANYA dibaca dari env dan ditulis
ke config SEMENTARA di /tmp — tidak pernah masuk file workspace.
"""
import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(BASE, "freqtrade", "config.json")
TMP_CFG = "/tmp/ft-config-run.json"

proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")

# CCXT async memakai cafile=certifi (tidak kenal CA egress runtime).
# Buat bundle gabungan di /tmp (ephemeral): certifi + CA egress runtime.
import certifi
_ca_runtime = os.environ.get("SSL_CERT_FILE") or "/run/hatch/egress-tls/ca-bundle.pem"
_ca_combined = "/tmp/ca-combined.pem"
with open(_ca_combined, "wb") as _f:
    _f.write(open(certifi.where(), "rb").read())
    _f.write(open(_ca_runtime, "rb").read())

cfg = json.load(open(CFG))
# ccxt_config ikut ter-merge ke async juga, jadi proxy sync/async harus
# dipisah: httpsProxy hanya di ccxt_sync_config, aiohttp_proxy hanya di
# ccxt_async_config. Kalau keduanya ada di async -> "multiple proxies".
cfg["exchange"]["ccxt_sync_config"] = {
    "enableRateLimit": True,
    "httpsProxy": proxy,
    "options": {"fetchMarkets": ["spot"]},
    "urls": {"api": {"public": "https://data-api.binance.vision/api/v3"}},
}
cfg["exchange"]["ccxt_async_config"] = {
    "enableRateLimit": True,
    "aiohttp_proxy": proxy,
    "cafile": _ca_combined,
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
    "--export-filename", "r1_backtest_trades",
]
r = subprocess.run(cmd, capture_output=True, text=True)
sys.stdout.write(r.stdout)
sys.stderr.write(r.stderr)
print("EXIT CODE:", r.returncode)
