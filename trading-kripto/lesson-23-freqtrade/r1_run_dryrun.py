"""Wrapper L23 R1 (dry-run): jalankan Freqtrade trade --dry-run ASLI sebentar.

Mode dry-run Freqtrade memakai data harga live tapi TIDAK mengirim order
nyata ke exchange (order disimulasikan lokal). Dijalankan dengan timeout
singkat (~60 dtk) hanya untuk membuktikan bot bisa start, membaca pasar,
dan mengeksekusi sinyal secara simulasi — lalu dihentikan.
Config runtime ditulis ke /tmp (berisi proxy dari env), bukan ke workspace.
"""
import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(BASE, "freqtrade", "config.json")
TMP_CFG = "/tmp/ft-config-run.json"

proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")

import certifi
_ca_runtime = os.environ.get("SSL_CERT_FILE") or "/run/hatch/egress-tls/ca-bundle.pem"
_ca_combined = "/tmp/ca-combined.pem"
if not os.path.exists(_ca_combined):
    with open(_ca_combined, "wb") as _f:
        _f.write(open(certifi.where(), "rb").read())
        _f.write(open(_ca_runtime, "rb").read())

cfg = json.load(open(CFG))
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
    "/home/hatch/.venv-ft/bin/freqtrade", "trade",
    "--dry-run",
    "--config", TMP_CFG,
    "--userdir", os.path.join(BASE, "freqtrade", "user_data"),
    "--strategy", "ContohStrategiEMA",
]
try:
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=75)
    sys.stdout.write(r.stdout[-6000:])
    sys.stderr.write(r.stderr[-3000:])
    print("EXIT CODE:", r.returncode)
except subprocess.TimeoutExpired as e:
    out = (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
    err = (e.stderr or b"").decode(errors="replace") if isinstance(e.stderr, bytes) else (e.stderr or "")
    sys.stdout.write(out[-6000:])
    sys.stderr.write(err[-3000:])
    print("TIMEOUT 75 dtk: bot masih berjalan saat dihentikan (diharapkan — mode trade jalan terus).")
