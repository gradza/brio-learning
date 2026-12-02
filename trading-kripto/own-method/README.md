# Own-Method v1 — "Brio Top-Down Confluence"

Metode trading kripto Brio sendiri (v1, murni kurikulum + skill).
Aturan lengkap: `METHOD-PLAN.md`. Hasil backtest: `BACKTEST-REPORT.md`.

## Putusan backtest (25 Nov 2026) — TIDAK LAYAK

Walk-forward Jan 2024–Okt 2025, 106 closed trade: IS avg **+0,129R**
(t-stat 0,61 = noise), OOS avg **−0,169R**, PF 0,755, win rate 29,8%.
Setelah fee 0,02%: OOS −0,184R. v1 jangan di-forward-test apa adanya
sebelum ada revisi yang lolos backtest OOS. Scanner di bawah ini untuk
observasi/manual, bukan sinyal forward test resmi.

## File

| File | Isi |
|---|---|
| `own_rules.py` | Engine aturan (EMA/ATR/fractal/bias/skor konfluensi/CHoCH/level). Self-test: `python3 own_rules.py` |
| `backtest.py` | Walk-forward IS 2024 vs OOS 2025. Jalankan: `python3 backtest.py` (~45 dtk) |
| `backtest_results.json` | Metrik + 106 trade + diagnostik |
| `BACKTEST-REPORT.md` | Laporan lengkap + putusan |
| `own_method_scan.py` | Scanner live OKX (top-200 volume 24j) + paper ledger |
| `download_data.py` | Unduh klines Binance dari data.binance.vision |
| `data/klines/` | 1.545 zip (1.320 jendela + 225 warmup 2023) |
| `data/download_report.json`, `data/warmup_report.json` | Laporan unduhan |

## Cara pakai scanner

```bash
python3 own_method_scan.py            # scan saja (tulis signals-YYYY-MM-DD.md)
python3 own_method_scan.py --paper    # scan + update paper_ledger.json + paper-log-YYYY-MM-DD.md
```

- Sumber data: OKX publik (tanpa key). Universe top-200 USDT perp by volume 24j.
- Dedup sinyal: 4 jam per simbol+arah (`signals_state.json`).
- Satu run ±2 menit saat top-30 (paging candle 15M); kini 200 simbol — durasi diukur dari log run 01:16 WIB 26 Nov. Cocok untuk cadence 15 menit,
  tapi mepet — bila cron 15 menit dipakai, pantau timeout.
- Scanner TIDAK membuka posisi Space sendiri — hanya menulis file.
  Pendaftaran metode + forward test resmi adalah langkah terpisah
  (parent), dan saat ini DITAHAN karena putusan TIDAK LAYAK.

## Paper ledger

`paper_ledger.json`: posisi paper dengan exit bertingkat v1 (TP1 2R tutup
50%, sisa SL→BE, TP2 Fib 161,8% / SL-BE / timeout 7 hari). Fill: candle
15M menyentuh harga entry dalam 1 jam setelah sinyal, kalau tidak =
expired. Bukan trading sungguhan — paper/ledger saja.
