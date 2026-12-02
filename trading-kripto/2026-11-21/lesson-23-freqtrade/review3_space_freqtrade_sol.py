"""L23 Putaran 3 RESMI (reviewId 48) — Backtest + dry-run Freqtrade ASLI.

Strategi BARU vs putaran 1 & 2: StrategiEMARSI50_SOL (SOL/USDT 1h;
EMA 12/26 + RSI 14 + filter EMA 50; entry hanya saat EMA12 cross-up,
close > EMA50, RSI < 65; exit saat RSI > 75 atau EMA12 cross-down;
stoploss -2%; risiko maks 1%/trade -> stake 100 USDT, rugi maks 2 USDT
= 0,2% wallet $1.000).
- Unduh 720 candle H1 (30 hari terakhir) dari data-api.binance.vision
  (api.binance.com = HTTP 451 dari VM ini; pola sama seperti putaran 1-2).
- Backtest 30 hari, lalu dry-run wallet virtual $1.000.
- TIGA JEBAKAN LINGKUNGAN putaran 2 dihindari di sini:
  (1) initial_state = "running" di config (default 2026.10 = STOPPED);
  (2) config ditulis SEGAR dari env sesaat sebelum jalan (kredensial
      egress proxy dirotasi; config lama kena HTTP 407);
  (3) "enable_ws": false di config exchange (websocket stream.binance.com
      gagal SSL wrong version; pakai REST polling).
- Config runtime ditulis ke /tmp (berisi proxy) — tidak ada kredensial
  di workspace. Log mentah disanitasi sebelum disimpan. Tanpa API key
  live, tanpa uang asli.

Pemakaian:
  python3 review3_space_freqtrade_sol.py download   # unduh data saja
  python3 review3_space_freqtrade_sol.py backtest   # backtest saja
  python3 review3_space_freqtrade_sol.py dryrun [detik]  # dry-run
  python3 review3_space_freqtrade_sol.py all       # download+backtest
"""
import datetime
import json
import os
import re
import subprocess
import sys

import certifi
import requests

BASE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(BASE, "freqtrade", "config.json")
USERDIR = os.path.join(BASE, "freqtrade", "user_data")
DATAFILE = os.path.join(USERDIR, "data", "binance", "SOL_USDT-1h.json")
TMP_CFG = "/tmp/ft-config-r3-space.json"
FREQ = "/home/hatch/.venv-ft/bin/freqtrade"

proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
_ca_runtime = os.environ.get("SSL_CERT_FILE") or "/run/hatch/egress-tls/ca-bundle.pem"
_ca_combined = "/tmp/ca-combined.pem"
if not os.path.exists(_ca_combined):
    with open(_ca_combined, "wb") as _f:
        _f.write(open(certifi.where(), "rb").read())
        _f.write(open(_ca_runtime, "rb").read())


def sanitize(text):
    """Ganti kredensial proxy di log mentah jadi [REDACTED]."""
    if not text:
        return ""
    text = re.sub(r"(https?://)[^/\s:@]+:[^/\s@]+@", r"\1[REDACTED]@", text)
    return text


def download_data():
    url = "https://data-api.binance.vision/api/v3/klines"
    params = {"symbol": "SOLUSDT", "interval": "1h", "limit": 720}
    r = requests.get(url, params=params, proxies={"https": proxy},
                     verify=_ca_combined, timeout=60)
    r.raise_for_status()
    kl = r.json()
    rows = [[int(k[0]), float(k[1]), float(k[2]), float(k[3]),
             float(k[4]), float(k[5])] for k in kl]
    json.dump(rows, open(DATAFILE, "w"))
    f = datetime.datetime.fromtimestamp(rows[0][0] / 1000, datetime.timezone.utc)
    l = datetime.datetime.fromtimestamp(rows[-1][0] / 1000, datetime.timezone.utc)
    print(f"Data: {len(rows)} candle SOL/USDT 1h, {f} s.d. {l} UTC, "
          f"close terakhir {rows[-1][4]}")
    return f, l


def buat_config():
    """Tulis config SEGAR dari env — panggil sesaat sebelum tiap jalan."""
    cfg = json.load(open(CFG))
    cfg["dry_run"] = True
    cfg["dry_run_wallet"] = 1000
    cfg["stake_amount"] = 100
    cfg["max_open_trades"] = 1
    cfg["timeframe"] = "1h"
    cfg["stoploss"] = -0.02
    # PENTING: config.json dasar punya minimal_roi {"0": 0.05} yang
    # meng-override strategi; set ke 1.0 agar ROI praktis mati dan exit
    # hanya lewat exit_trend / stoploss (sesuai latihan putaran 3).
    cfg["minimal_roi"] = {"0": 1.0}
    cfg["initial_state"] = "running"
    cfg["exchange"]["pair_whitelist"] = ["SOL/USDT"]
    cfg["exchange"]["enable_ws"] = False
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


def backtest():
    f, l = download_data()
    buat_config()
    tr = f.strftime("%Y%m%d") + "-" + l.strftime("%Y%m%d")
    cmd = [FREQ, "backtesting", "--config", TMP_CFG, "--userdir", USERDIR,
           "--strategy", "StrategiEMARSI50_SOL",
           "--timerange", tr, "--export", "trades",
           "--export-filename", "r3_space_sol_ema50"]
    print(f"\n===== BACKTEST 30 hari ({tr}) =====")
    r = subprocess.run(cmd, capture_output=True, text=True)
    sys.stdout.write(sanitize(r.stdout))
    sys.stderr.write(sanitize(r.stderr))
    print("EXIT CODE:", r.returncode)
    return r


def dryrun(seconds=3600):
    buat_config()
    cmd = [FREQ, "trade", "--dry-run", "--config", TMP_CFG,
           "--userdir", USERDIR, "--strategy", "StrategiEMARSI50_SOL",
           "--db-url", "sqlite:///" + os.path.join(BASE, "tradesv3.dryrun.r3.sqlite")]
    print(f"\n===== DRY-RUN ({seconds} dtk, lalu dihentikan) =====")
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=seconds)
        sys.stdout.write(sanitize(r.stdout[-8000:]))
        sys.stderr.write(sanitize(r.stderr[-3000:]))
        print("EXIT CODE:", r.returncode)
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        err = e.stderr.decode(errors="replace") if isinstance(e.stderr, bytes) else (e.stderr or "")
        sys.stdout.write(sanitize(out[-8000:]))
        sys.stderr.write(sanitize(err[-3000:]))
        print(f"TIMEOUT {seconds} dtk: bot masih berjalan saat dihentikan "
              "(diharapkan — mode trade jalan terus).")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode == "download":
        download_data()
    elif mode == "backtest":
        backtest()
    elif mode == "dryrun":
        dryrun(int(sys.argv[2]) if len(sys.argv) > 2 else 3600)
    elif mode == "all":
        backtest()
        print("\n[all] backtest selesai; jalankan dryrun terpisah agar "
              "melewati tutup candle 1h berikutnya.")
    else:
        print("mode: download | backtest | dryrun [detik] | all")
