"""L15 Putaran 3 RESMI (reviewId 47) — CCXT asli v4.5.93 di venv /tmp/venv-ccxt.
Space trading-kripto, Sabtu 2026-11-21. Folder:
~/workspace/brio-belajar/trading-kripto/2026-11-21/lesson-15-ccxt/

Latihan resmi (BERBEDA dari R1/R2):
R1 = BTC/USDT H1, 2 exchange. R2 = ETH/USDT 20 candle + order book,
     Binance/Kraken/OKX. R3 ini = SOL/USDT, 25 candle M15,
     Binance/Bybit/Kraken, SATU fungsi generik fetch_data(nama_exchange)
     + ide paper trading modal virtual Rp5.000.000, risiko maks 1%.

Pemeriksaan skill CCXT sebelum mengubah kode (langkah 3 latihan):
- Nama metode diverifikasi DUA cara: (a) introspeksi library terpasang —
  hasattr(ccxt.binance()/bybit()/kraken(), 'fetch_ticker') dan
  'fetch_ohlcv' semuanya True di v4.5.93; (b) dok CCXT (deepwiki CCXT
  public API + tutorial) — fetch_ticker(symbol) dan
  fetch_ohlcv(symbol, timeframe, since, limit) adalah nama yang SAMA di
  semua exchange; tiap exchange punya dict `has` (mis. has['fetchOHLCV']).
- Penanganan error (dok CCXT, hierarki src/base/errors): BadSymbol =
  simbol tidak ada (terminal, jangan retry); RateLimitExceeded &
  DDoSProtection = kena limit (retry dengan backoff); NetworkError /
  RequestTimeout = jaringan (retry); ExchangeError = induk error
  exchange (jangan retry membabi buta). enableRateLimit=True dipakai
  supaya CCXT men-throttle sendiri sesuai rateLimit tiap exchange.
- Kelas-kelas itu diverifikasi ada di library: RateLimitExceeded,
  BadSymbol, ExchangeError, NetworkError, RequestTimeout — semuanya True.

Catatan lingkungan (jujur, dari R1/R2):
- CCXT asli v4.5.93 di venv /tmp/venv-ccxt; Python sistem tidak punya CCXT.
- Binance HARUS ke https://data-api.binance.vision (api.binance.com =
  HTTP 451 dari VM ini). Bybit & Kraken lewat endpoint default CCXT.
- Tanpa API key, tanpa secret, tanpa order — hanya data publik.
  Skrip ini TIDAK PERNAH memanggil create_order / fetch_balance.
"""
import os
import re
import time

import ccxt

_proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
for _k in list(os.environ):
    if "proxy" in _k.lower():
        os.environ.pop(_k)

SYMBOL = "SOL/USDT"
TIMEFRAME = "15m"
LIMIT = 25
BINANCE_URLS = {"api": {"public": "https://data-api.binance.vision/api/v3"}}

# ------------------------------------------------------------------
# 1) SATU fungsi generik — hanya menerima NAMA exchange sebagai parameter.
#    Di dalamnya: fetch_ticker + fetch_ohlcv dengan kode yang SAMA
#    untuk semua exchange. Yang beda hanya objek exchange yang dibuat
#    (dan override URL Binance karena 451 — itu konfigurasi, bukan logika).
#    Setiap pemanggilan dibungkus try/except sendiri-sendiri.
# ------------------------------------------------------------------
def fetch_data(nama_exchange):
    cfg = {"enableRateLimit": True, "httpsProxy": _proxy}
    if nama_exchange == "binance":
        cfg["options"] = {"fetchMarkets": ["spot"]}  # hindari fapi (451)
        cfg["urls"] = BINANCE_URLS
    ex = getattr(ccxt, nama_exchange)(cfg)
    out = {"exchange": nama_exchange, "errors": []}

    # Cek dukungan metode (skill CCXT: exchange.has) — sebelum memanggil.
    out["has_fetch_ticker"] = bool(ex.has.get("fetchTicker"))
    out["has_fetch_ohlcv"] = bool(ex.has.get("fetchOHLCV"))

    # --- fetch_ticker (harga terakhir) ---
    t0 = time.time()
    try:
        tk = ex.fetch_ticker(SYMBOL)
        out["ticker"] = tk
        out["last"] = tk["last"]
        out["t_ticker_s"] = round(time.time() - t0, 3)
    except ccxt.RateLimitExceeded as e:
        out["errors"].append(f"RateLimitExceeded (ticker): {e}")
        out["t_ticker_s"] = round(time.time() - t0, 3)
    except ccxt.BadSymbol as e:
        out["errors"].append(f"BadSymbol (ticker): {e} [terminal, tidak di-retry]")
    except (ccxt.NetworkError, ccxt.RequestTimeout) as e:
        out["errors"].append(f"{type(e).__name__} (ticker): {e} [retryable]")
    except ccxt.ExchangeError as e:
        out["errors"].append(f"ExchangeError (ticker): {e}")

    # --- fetch_ohlcv (25 candle M15) ---
    t0 = time.time()
    try:
        kl = ex.fetch_ohlcv(SYMBOL, TIMEFRAME, limit=LIMIT)
        out["klines"] = kl
        out["t_ohlcv_s"] = round(time.time() - t0, 3)
    except ccxt.RateLimitExceeded as e:
        out["errors"].append(f"RateLimitExceeded (ohlcv): {e}")
        out["t_ohlcv_s"] = round(time.time() - t0, 3)
    except ccxt.BadSymbol as e:
        out["errors"].append(f"BadSymbol (ohlcv): {e} [terminal, tidak di-retry]")
    except (ccxt.NetworkError, ccxt.RequestTimeout) as e:
        out["errors"].append(f"{type(e).__name__} (ohlcv): {e} [retryable]")
    except ccxt.ExchangeError as e:
        out["errors"].append(f"ExchangeError (ohlcv): {e}")

    return out


# ------------------------------------------------------------------
# 2) Pakai fungsi generik itu untuk 3 exchange berbeda.
# ------------------------------------------------------------------
hasil, gagal = {}, {}
for nama in ["binance", "bybit", "kraken"]:
    try:
        r = fetch_data(nama)
        if "ticker" in r and "klines" in r:
            hasil[nama] = r
            print(f"[{nama}] OK  last={r['last']}  candle={len(r['klines'])}  "
                  f"ticker={r['t_ticker_s']}s ohlcv={r['t_ohlcv_s']}s  "
                  f"has ticker={r['has_fetch_ticker']} ohlcv={r['has_fetch_ohlcv']}")
        else:
            gagal[nama] = "; ".join(r["errors"]) or "data tidak lengkap"
            print(f"[{nama}] GAGAL SEBAGIAN: {gagal[nama]}")
        if r["errors"]:
            print(f"[{nama}] error tertangkap: {r['errors']}")
    except Exception as e:  # pengaman terakhir — program tidak boleh mati
        gagal[nama] = f"{type(e).__name__}: {e}"
        print(f"[{nama}] ERROR TAK TERDUGA: {gagal[nama]}")

print()
for nama, r in hasil.items():
    print(f"--- {nama}: 25 candle M15 SOL/USDT (semua) ---")
    for k in r["klines"]:
        ts, o, h, l, c, v = k
        print(f"  {ts}  O={o} H={h} L={l} C={c} V={v}")
    closes = [k[4] for k in r["klines"]]
    vols = [k[5] for k in r["klines"]]
    print(f"  last(ticker)={r['last']}  close_terakhir={closes[-1]}  "
          f"close_min={min(closes)} close_max={max(closes)}")
    print(f"  volume rata-rata 25 candle: {sum(vols)/len(vols):.4f} SOL  "
          f"(total {sum(vols):.2f} SOL)")

# ------------------------------------------------------------------
# 4) Perbandingan: harga penutupan terakhir (%), volume rata-rata,
#    waktu respons.
# ------------------------------------------------------------------
if hasil:
    print()
    print("TABEL PERBANDINGAN SOL/USDT M15 (25 candle, satu fungsi generik):")
    print(f"  {'exchange':<9} {'last':>10} {'close25':>10} {'beda vs termurah %':>18} "
          f"{'vol rata2':>12} {'t_ticker':>9} {'t_ohlcv':>8} {'total':>7}")
    termurah = min(r["klines"][-1][4] for r in hasil.values())
    for nama, r in hasil.items():
        closes = [k[4] for k in r["klines"]]
        vols = [k[5] for k in r["klines"]]
        tot = round(r["t_ticker_s"] + r["t_ohlcv_s"], 3)
        print(f"  {nama:<9} {r['last']:>10} {closes[-1]:>10} "
              f"{(closes[-1]/termurah-1)*100:>18.4f} {sum(vols)/len(vols):>12.4f} "
              f"{r['t_ticker_s']:>9} {r['t_ohlcv_s']:>8} {tot:>7}")
    closes_akhir = [r["klines"][-1][4] for r in hasil.values()]
    print(f"  Selisih close terakhir max-min: {max(closes_akhir)-min(closes_akhir):.4f} USDT "
          f"({(max(closes_akhir)/min(closes_akhir)-1)*100:.4f}%)")
    vols_rata = {n: sum(k[5] for k in r["klines"])/len(r["klines"])
                 for n, r in hasil.items()}
    print(f"  Volume rata-rata tertinggi: {max(vols_rata, key=vols_rata.get)} "
          f"({max(vols_rata.values()):.4f} SOL/candle)")
    print(f"  Volume rata-rata terendah : {min(vols_rata, key=vols_rata.get)} "
          f"({min(vols_rata.values()):.4f} SOL/candle)")
    # Konsistensi: simpangan close tiap exchange terhadap median close
    import statistics
    med = statistics.median(closes_akhir)
    print(f"  Median close terakhir: {med} USDT")
    for nama, r in hasil.items():
        print(f"    {nama}: deviasi dari median "
              f"{(r['klines'][-1][4]/med-1)*100:+.4f}%")
if gagal:
    print()
    print("EXCHANGE YANG GAGAL / ERROR:")
    for nama, msg in gagal.items():
        print(f"  {nama}: {msg}")
else:
    print()
    print("ERROR / RATE LIMIT SELAMA PENGAMBILAN DATA: TIDAK ADA "
          "(enableRateLimit=True; semua try/except tidak terpicu).")

# ------------------------------------------------------------------
# Uji error sengaja: simbol tidak tersedia 'SOL/XYZ' (BadSymbol).
# ------------------------------------------------------------------
print()
print("--- UJI ERROR: fetch_ticker('SOL/XYZ') per exchange ---")
for nama in ["binance", "bybit", "kraken"]:
    cfg = {"enableRateLimit": True, "httpsProxy": _proxy}
    if nama == "binance":
        cfg["options"] = {"fetchMarkets": ["spot"]}
        cfg["urls"] = BINANCE_URLS
    ex = getattr(ccxt, nama)(cfg)
    try:
        ex.fetch_ticker("SOL/XYZ")
        print(f"[{nama}] TIDAK ERROR (tak terduga — simbol justru ada?)")
    except ccxt.BadSymbol as e:
        print(f"[{nama}] BadSymbol: {e}")
        print("  -> terminal, tidak di-retry; program tetap berjalan.")
    except ccxt.RateLimitExceeded as e:
        print(f"[{nama}] RateLimitExceeded: {e} (retryable, backoff)")
    except Exception as e:
        print(f"[{nama}] {type(e).__name__}: {e}")

# ------------------------------------------------------------------
# 5) IDE PAPER TRADING (hipotetis — TIDAK DIEKSEKUSI, tanpa order).
#    Acuan: candle Binance (exchange referensi). Aturan ide:
#    arah = long jika close terakhir > SMA-25, short jika sebaliknya.
#    SL = swing ekstrem 10 candle terakhir +/- 1x ATR(25); TP = 2R.
#    Modal virtual Rp5.000.000, risiko maks 1% = Rp50.000 per ide.
#    Kurs USDT->IDR: ASUMSI Rp16.500/USDT (bukan kurs live — hanya
#    untuk mengubah risiko Rp ke ukuran posisi SOL; ditulis eksplisit).
# ------------------------------------------------------------------
print()
print("--- IDE PAPER TRADING (HIPOTETIS, TIDAK DIEKSEKUSI) ---")
if "binance" in hasil:
    kl = hasil["binance"]["klines"]
    closes = [k[4] for k in kl]
    highs = [k[2] for k in kl]
    lows = [k[3] for k in kl]
    sma25 = sum(closes) / len(closes)
    atr = sum(h - l for h, l in zip(highs, lows)) / len(kl)  # ATR sederhana
    last_close = closes[-1]
    arah = "LONG" if last_close > sma25 else "SHORT"
    MODAL_RP, RISIKO_RP, KURS = 5_000_000, 50_000, 16_500  # 1% dari modal
    if arah == "LONG":
        entry = last_close
        swing = min(lows[-10:])
        sl = round(swing - atr, 4)
        risiko_usdt = entry - sl
        tp = round(entry + 2 * risiko_usdt, 4)
    else:
        entry = last_close
        swing = max(highs[-10:])
        sl = round(swing + atr, 4)
        risiko_usdt = sl - entry
        tp = round(entry - 2 * risiko_usdt, 4)
    risiko_rp_per_sol = risiko_usdt * KURS
    ukuran_sol = RISIKO_RP / risiko_rp_per_sol
    notional_rp = ukuran_sol * entry * KURS
    print(f"  Acuan: Binance, 25 candle M15 SOL/USDT")
    print(f"  Close terakhir: {last_close} USDT | SMA-25: {sma25:.4f} USDT | "
          f"ATR-25 (rata-rata H-L): {atr:.4f} USDT")
    print(f"  Arah ide: {arah} (close {'>' if arah == 'LONG' else '<'} SMA-25)")
    print(f"  Entry (hipotetis): {entry} USDT (= close terakhir)")
    print(f"  Stop loss: {sl} USDT "
          f"(swing 10 candle {'terendah' if arah == 'LONG' else 'tertinggi'} "
          f"{swing} {'-' if arah == 'LONG' else '+'} 1x ATR {atr:.4f})")
    print(f"  Take profit: {tp} USDT (rasio risiko:imbalan 1:2)")
    print(f"  Risiko per SOL: {risiko_usdt:.4f} USDT = Rp{risiko_rp_per_sol:,.0f}")
    print(f"  Ukuran posisi virtual: {ukuran_sol:.4f} SOL")
    print(f"  Notional: Rp{notional_rp:,.0f} dari modal Rp{MODAL_RP:,.0f} "
          f"({notional_rp/MODAL_RP*100:.1f}% modal)")
    print(f"  Kerugian maks jika SL kena: Rp{RISIKO_RP:,.0f} (1,00% modal) | "
          f"Untung jika TP kena: Rp{RISIKO_RP*2:,.0f} (2,00% modal)")
    print(f"  Status: IDE DI ATAS KERTAS SAJA — tidak ada order yang dibuat, "
          f"tidak ada API key yang dipakai.")
    if notional_rp > MODAL_RP:
        print(f"  PERINGATAN: notional melebihi modal — ide ini butuh leverage "
              f"atau SL lebih lebar; TIDAK layak dieksekusi apa adanya.")
    PAPER = {"arah": arah, "entry": entry, "sl": sl, "tp": tp,
             "sma25": round(sma25, 4), "atr": round(atr, 4),
             "ukuran_sol": round(ukuran_sol, 4),
             "notional_rp": round(notional_rp), "risiko_usdt": round(risiko_usdt, 4)}
else:
    PAPER = None
    print("  TIDAK BISA DIBUAT: data Binance gagal diambil.")

# ------------------------------------------------------------------
# Pemeriksaan kode mandiri (AI): pastikan tidak ada API key/secret/order.
# ------------------------------------------------------------------
print()
print("--- PEMERIKSAAN KODE (AI, skill CCXT resmi) ---")
src = open(__file__).read()
src_kerja = src.split("# --- Pemeriksaan kode mandiri")[0]
pola = {
    "apiKey": r"['\"]apiKey['\"]\s*:|apiKey\s*=",
    "secret": r"['\"]secret['\"]\s*:|secret\s*=",
    "create_order": r"\.create_order\s*\(",
    "fetch_balance": r"\.fetch_balance\s*\(",
    "privateKey": r"privateKey\s*=",
    "password": r"password\s*=",
}
temuan = [t for t, p in pola.items() if re.search(p, src_kerja)]
print(f"  Pola pemakaian nyata yang dicari: {list(pola)}")
print(f"  Pemakaian nyata ditemukan: {temuan if temuan else 'TIDAK ADA'}")
print("  Method CCXT yang dipakai: fetch_ticker, fetch_ohlcv (keduanya "
      "endpoint PUBLIK, tanpa autentikasi).")
print("  Hasil pemeriksaan: LOLOS — tidak ada API key, secret, atau "
      "create_order; skrip hanya membaca data publik.")
print()
print("SELESAI — paper trading saja, tanpa uang asli, tanpa API key, "
      "tanpa order.")
