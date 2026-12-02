# Brio Trade Advisor — MVP (Fase 1)

**Rekomendasi entry + exit saja. Bukan auto trading, bukan live trading, bukan order.**
CLI + laporan markdown. Data publik (OKX + CoinGecko, tanpa API key).
Dibangun 25 Nov 2026 atas persetujuan Melatix ("lanjut", 05:06 WIB),
mengikuti riset `../SNAPTRADER-RISET.md` §5–§6.

## Status mesin sinyal — PENTING

- **Mesin interim (saat ini): MK-method** (`engine_mk.py`, membungkus
  `../mk-method/mk_rules.py`). Dipakai supaya advisor jalan end-to-end hari ini.
- **Own-method v1 belum mendarat** saat MVP ini dibangun (cron
  `own-method-compose` jalan 25 Nov 07:00 WIB; belum ada
  `../own-method/METHOD-PLAN.md`). Advisor dirancang siap swap — lihat
  "Cara swap mesin ke own-method v1" di bawah.
- JANGAN mengarang aturan own-method: sampai v1 ada, mesin = MK-method, dan
  semua angka backtest di `BACKTEST-REPORT.md` adalah angka **MK + gate
  advisor**, bukan angka own-method.

## Cara menjalankan

```bash
cd ~/workspace/brio-belajar/trading-kripto/trade-advisor

# Scan watchlist (top 15 gainers + top 15 losers, vol 24j > $5M), rekomendasi saja
python3 advisor.py

# + update paper ledger advisor sendiri + paper log
python3 advisor.py --paper

# Analisis satu simbol (dua arah), akun $1.000, risiko 0,5%/trade
python3 advisor.py --symbol BTC --paper --account-usd 1000 --risk-pct 0.5

# Gate konfluensi lebih ketat (4/5) / mesin lain
python3 advisor.py --min-confluence 4
python3 advisor.py --engine own-method   # hanya bila sudah terdaftar (lihat bawah)

# Backtest (Binance 15M Jan-Okt 2025, 15 simbol, screened)
python3 backtest_advisor.py
```

Default: akun $10.000, risiko 0,25%/trade (panduan backtest MK: max DD ~96R),
gate konfluensi >= 3/5.

## Arsitektur

```
advisor.py          CLI: screening (reuse mk_method_scan) -> analisis -> laporan + ledger
context.py          precompute() indikator per simbol; build_context() per sinyal;
                    analyze() = engine + skor + gate + bear case
analysis.py         indikator & struktur: RSI(14), swing high/low, FVG,
                    HH/HL-LH/LL, BoS/CoC, Fib 161,8%, resample 1H/4H
confluence.py       skor konfluensi /5 + gate deterministik + bear case
engine.py           interface mesin sinyal + registry ENGINES + load_engine()
engine_mk.py        mesin interim MK-method (mk_rules.evaluate + compute_levels)
sizing.py           position sizing dari ukuran akun + % risiko
backtest_advisor.py backtest vs baseline MK screened (apel-ke-apel)
```

Mesin sinyal itu **satu fungsi yang bisa diganti**:

```python
generate_signal(candles15, i, direction, ctx) -> signal dict | None
```

Signal wajib berisi: `direction, entry, sl, tp1, tp2, risk, risk_pct,
engine, metrics{body_frac, wick_frac, vol_ratio_prev, engulfing}`.
Advisor (skor, gate, sizing, laporan, ledger) tidak berubah saat mesin diganti.

## Pipeline per token per run

1. Ambil kline OKX: 15M (300 candle), 1H (120), 4H (120) — publik, tanpa key.
2. Hitung: EMA 21/50/200, ATR(14), RSI(14), swing high/low, zona S/R
   terdekat, FVG, struktur pasar (HH/HL/LH/LL, BoS/CoC), volume relatif.
3. Mesin sinyal (interim MK): close 15M di atas/di bawah EMA 21, body >= 60%,
   wick sisi-trade <= 20%, volume >= 1,5x candle sebelumnya, avoid-filter ON.
4. Skor konfluensi /5 (definisi terukur — lihat tabel di bawah).
5. Gate deterministik (Python, BUKAN LLM): konfluensi >= 3/5; bias 1H EMA50
   DAN 4H EMA50 searah; R:R >= 1,5; SL valid.
6. Lolos -> LONG/SHORT + entry (limit), SL (level logis), TP1 2R, TP2 3R
   (atau Fib 161,8% bila jatuh di antara TP1 dan 5R), invalidation, bear case,
   position sizing.
7. Output: `reports/advisor-YYYY-MM-DD-HHMM.md` + `signals-YYYY-MM-DD.md` +
   `runs/YYYYMMDD-HHMM.json` + (dengan `--paper`) `paper_ledger.json` dan
   `paper-log-YYYY-MM-DD.md` — format ledger SAMA dengan mk-method
   (id `{simbol}-{arah}-{signal_ts_ms}`, fill 1 jam, TP1/SL/timeout 48 jam)
   agar bisa di-forward-test dan dievaluasi dengan cara yang sama.
   Ledger ini MILIK ADVISOR SENDIRI — ledger forward test yang sedang jalan
   (mk-method, mtf, sl05atr, mtf-sl05atr) tidak pernah disentuh.

## Definisi skor konfluensi /5

Setiap komponen 0 atau 1, dihitung dari candle 15M pada candle sinyal (kecuali
disebut lain). Tidak ada penilaian LLM.

| # | Komponen | Definisi TERUKUR (1 poin bila terpenuhi) |
|---|----------|------------------------------------------|
| 1 | tren | EMA 21 dan close 15M berada di sisi yang sama dari EMA 50 (long: keduanya di atas; short: keduanya di bawah) |
| 2 | level | S/R swing terdekat (support untuk long / resistance untuk short, dari 100 candle terakhir) berjarak <= 1,5x ATR dari entry, ATAU entry berjarak <= 1,0x ATR dari batas zona FVG yang belum terisi searah trade |
| 3 | candle | Body candle sinyal >= 75% range ATAU engulfing searah trade (lebih ketat dari minimum engine 60%) |
| 4 | momentum | RSI(14) 15M: long 50 < RSI < 75; short 25 < RSI < 50 (momentum searah, tidak overextended) |
| 5 | volume | Volume candle sinyal >= 1,5x candle sebelumnya DAN di atas rata-rata 20 candle |

Gate minimum default: **>= 3/5** (`--min-confluence` untuk mengubah).

## Gate deterministik

| Gate | Aturan |
|------|--------|
| G1 konfluensi | skor >= 3/5 (default) |
| G2 bias HTF | close 1H terakhir yang sudah close penuh vs EMA 50 (1H) DAN close 4H terakhir vs EMA 50 (4H) harus searah trade ("jangan trade LTF melawan bias HTF") |
| G3 R:R | (TP1 - entry) / risk >= 1,5 (level MK memberi tepat 2,0 — gate ini mengikat untuk mesin mendatang) |
| G4 SL valid | risk > 0 dan risk/entry >= 0,00001 |

## Cara swap mesin ke own-method v1

Begitu `../own-method/METHOD-PLAN.md` + scanner v1 ada (cron 07:00 WIB 25 Nov):

1. Buat `engine_ownmethod.py` di workdir ini, implementasi SATU fungsi
   `generate_signal(candles15, i, direction, ctx)` dengan kontrak di
   `engine.py` (entry/SL/TP1/TP2/risk + metrics body/wick/vol/engulfing).
   Aturan v1 diambil dari METHOD-PLAN.md v1 — jangan dikarang, jangan ditebak.
2. Daftarkan di `engine.py`: tambah `"own-method": "engine_ownmethod"`
   ke dict `ENGINES`.
3. Uji: `python3 advisor.py --symbol BTC --engine own-method` lalu
   `python3 backtest_advisor.py` (tambah varian own-method di script bila perlu).
4. Jangan hapus `engine_mk.py` — tetap jadi pembanding (baseline).

Catatan: own-method v2 (exit R/S + Fibo) adalah modul exit alternatif —
bila v2 mendarat, buat `engine_ownmethod_v2.py` dengan cara yang sama dan
daftarkan sebagai `"own-method-v2"`.

## Hasil backtest (Fase 1)

Lihat `BACKTEST-REPORT.md`. Ringkas: baseline MK screened direproduksi
(3.813 trade, avg +0,157R, PF 1,256 — vs publikasi 3.845 / +0,162R /
PF 1,264). Advisor (konfluensi >= 3 + gate HTF): 1.708 trade, avg +0,168R,
PF 1,275, MDD 33R (vs 96R baseline). Kenaikan avg R kecil dan belum
terbukti signifikan — yang jelas: filter TIDAK merusak edge dan memangkas
drawdown. TIDAK ada klaim "terbukti profit": forward test yang menentukan.

## Yang TIDAK ada di MVP (Fase 2+)

Upload screenshot, web UI, auto order, sinyal real-time push, multi-exchange
live, machine learning. Screenshot (bila diminta) = modul terpisah di Fase 3,
tetap lewat gate Python yang sama (LLM tidak menghitung).

## Batasan yang diketahui

- Backtest mengasumsikan entry terisi di close sinyal (kondisi fill limit
  tidak dimodelkan) — hasil sedikit optimistis, sama seperti baseline.
- EMA 200 butuh 200 candle 15M: backtest mulai di candle ke-250; live memakai
  300 candle OKX (cukup).
- FVG "terisi" didefinisikan sederhana (harga menembus seluruh zona).
- Aturan 30 trade berlaku: di bawah 30 closed trade, rekomendasi = opini,
  bukan sistem. Crash 20–21 Nov 2026 dikecualikan dari evaluasi apa pun.
