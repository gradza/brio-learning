"""L23 Putaran 2 RESMI (reviewId 45) — Backtest + dry-run Freqtrade ASLI.

Pasangan & timeframe BARU vs putaran 1/2 sebelumnya: SOL/USDT 1h
(R1: BTC/USDT 4h; R2 pekerja: ETH/USDT 4h). Strategi: StrategiEMARSI_SOL
(EMA 12/26 + RSI 14; enter saat EMA12 cross-up & RSI<65; exit saat
EMA12 cross-down ATAU RSI>70).
- Backtest 30 hari (2026-10-22 s.d. 2026-11-21, 720 candle 1h dari
  data-api.binance.vision) dengan stoploss -4%, lalu diulang -8%.
- Dry-run wallet virtual $1.000, stake 100 USDT, max 1 open trade.
- Config runtime ditulis ke /tmp (proxy dari env) — tidak ada kredensial
  di workspace. Tanpa API key live, tanpa uang asli.
"""
import json
import os
import subprocess
import sys

import certifi

BASE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(BASE, "freqtrade", "config.json")
USERDIR = os.path.join(BASE, "freqtrade", "user_data")
TMP_CFG = "/tmp/ft-config-r2-space.json"

proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
_ca_runtime = os.environ.get("SSL_CERT_FILE") or "/run/hatch/egress-tls/ca-bundle.pem"
_ca_combined = "/tmp/ca-combined.pem"
if not os.path.exists(_ca_combined):
    with open(_ca_combined, "wb") as _f:
        _f.write(open(certifi.where(), "rb").read())
        _f.write(open(_ca_runtime, "rb").read())


def buat_config(stoploss):
    cfg = json.load(open(CFG))
    cfg["dry_run"] = True
    cfg["dry_run_wallet"] = 1000
    cfg["stake_amount"] = 100
    cfg["max_open_trades"] = 1
    cfg["timeframe"] = "1h"
    cfg["stoploss"] = stoploss
    cfg["exchange"]["pair_whitelist"] = ["SOL/USDT"]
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
    return TMP_CFG


def backtest(stoploss, tag):
    buat_config(stoploss)
    cmd = [
        "/home/hatch/.venv-ft/bin/freqtrade", "backtesting",
        "--config", TMP_CFG,
        "--userdir", USERDIR,
        "--strategy", "StrategiEMARSI_SOL",
        "--timerange", "20261022-20261121",
        "--export", "trades",
        "--export-filename", tag,
    ]
    print(f"\n===== BACKTEST stoploss {stoploss*100:.0f}% ({tag}) =====")
    r = subprocess.run(cmd, capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    sys.stderr.write(r.stderr)
    print("EXIT CODE:", r.returncode)
    return r


def dryrun():
    buat_config(-0.04)
    cmd = [
        "/home/hatch/.venv-ft/bin/freqtrade", "trade",
        "--dry-run",
        "--config", TMP_CFG,
        "--userdir", USERDIR,
        "--strategy", "StrategiEMARSI_SOL",
    ]
    print("\n===== DRY-RUN (90 detik, lalu dihentikan) =====")
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        sys.stdout.write(r.stdout[-6000:])
        sys.stderr.write(r.stderr[-3000:])
        print("EXIT CODE:", r.returncode)
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        err = (e.stderr or b"").decode(errors="replace") if isinstance(e.stderr, bytes) else (e.stderr or "")
        sys.stdout.write(out[-6000:])
        sys.stderr.write(err[-3000:])
        print("TIMEOUT 90 dtk: bot masih berjalan saat dihentikan (diharapkan — mode trade jalan terus).")


if __name__ == "__main__":
    backtest(-0.04, "r2_space_sol_sl04")
    backtest(-0.08, "r2_space_sol_sl08")
    dryrun()
