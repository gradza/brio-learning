# Own-Method v2 — pembanding v1.1 (modul exit R/S + Fibonacci)

Entry/screening/SL/sizing SAMA PERSIS dengan own-method v1.1; yang berbeda
HANYA modul exit. Lihat `METHOD-PLAN.md` (definisi sub-varian) dan
`BACKTEST-REPORT.md` (hasil + putusan).

## Varian terpilih: D2

TP1 = 1,5R (50%, sama seperti v1.1); sisa 50% keluar saat close 15M
retrace ke Fib 0,618 dari entry → extreme berjalan sejak entry, atau
TP2 Fib 161,8% bila kena duluan, atau SL-breakeven; timeout 7 hari.

Backtest Jan 2024–Okt 2025 (69 entry v1.1 yang sama): D2 OOS avg
+0,019R, PF 1,034, n=31, MDD 3,89R — vs v1.1 TERKOREKSI OOS −0,001R.
**D2 tidak terbukti lebih baik dari v1.1** (selisih dalam noise); v2
didaftarkan sebagai pembanding forward test, bukan perbaikan.

## Temuan penting: angka v1.1 tersimpan overstatement

`backtest.py` v1 membukukan separuh pertama di TP1 sebagai +1,0R (nilai
v1.0, TP1 2R), padahal TP1 v1.1 = 1,5R × 50% = +0,75R. Semua 30 trade
TP1-hit kelebihan catat +0,25R. v1.1 yang benar: IS +0,219R (bukan
+0,330R), OOS −0,001R (bukan +0,104R). Detail + bukti:
`BACKTEST-REPORT.md` §2. `backtest.py` TIDAK diubah di sini — perbaikan
dilaporkan ke parent.

## File

| File | Isi |
|---|---|
| `METHOD-PLAN.md` | Definisi sub-varian (§1), kriteria pemilihan (§2), hasil (§3), forward test (§4), revisi (§5) |
| `BACKTEST-REPORT.md` | Laporan lengkap: verifikasi, koreksi v1.1, tabel varian, putusan |
| `v2_backtest.py` | Backtest: kontrol v1.1 + 6 varian + 2 gabungan + 2 diagnostik |
| `v2_backtest_results.json` | Metrik IS/OOS + fee + alasan-exit + daftar trade tiap varian |
| `control_v11_repro.json` | Control run (reproduksi eksak v1.1 tersimpan) |
| `control_v11_corrected.json` | 69 trade kontrol dengan outcome terkoreksi |
| `own_method_v2_scan.py` | Scanner live (OKX publik, tanpa key), modul exit D2 |
| `signals-YYYY-MM-DD.md` | Sinyal harian scanner |
| `paper_ledger.json` | Posisi paper D2 |
| `paper-log-YYYY-MM-DD.md` | Event paper harian |

## Cara pakai

```bash
# Backtest ulang (kontrol + semua varian; ~1 menit)
python3 v2_backtest.py
# ... memakai control tersimpan, tanpa menjalankan ulang backtest v1:
python3 v2_backtest.py --skip-control

# Scanner live (sekali jalan, tanpa cron)
python3 own_method_v2_scan.py            # scan saja
python3 own_method_v2_scan.py --paper    # scan + update paper ledger
```

Scanner: universe top-200 OKX USDT perps by volume 24j; sinyal didedup
4 jam per simbol+arah; fill paper bila candle 15M menyentuh entry dalam
1 jam; timeout posisi 7 hari dari fill. Paper/ledger saja — tidak ada
real trading, tidak ada API key.
