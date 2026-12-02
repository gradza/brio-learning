# L61 — Ronde 2: Audit Per Sistem (Bandingkan Dua Jurnal)

**Data:** sama seperti Ronde 1, dipisah per sistem.

## Latihan — bandingkan expectancy kedua sistem
| Sistem | Closed | WR | Avg win | Avg loss | Expectancy | Total R |
|---|---|---|---|---|---|---|
| mk-method (EMA21 15M) | 5 | 60% | +2,0R | −1,0R | **+0,8R** | +4,0R |
| mk-method-mtf (EMA50 MTF) | 3 | 33,3% | +2,0R | −1,0R | **−0,0R** | 0,0R |

**Analisis:** kedua sistem memakai TP1 +2R / SL −1R yang SAMA, jadi perbedaan expectancy murni dari win rate (60% vs 33%). Sampel kecil (5 dan 3 trade) — kesimpulan ini LEMAH secara statistik; butuh 30 trade (lihat L62) sebelum menilai sistem. MTF belum terbukti lebih buruk; baru "belum ada bukti".
**Pemicu emosi:** tidak ada trade diskresioner — semua sinyal otomatis. Satu-satunya intervensi manusia yang dicatat: tidak ada.
**Aturan jeda (penegasan Ronde 1):** kill-switch −2R harian + maks 6 posisi paralel.

## Kuis Ronde 2
**Q:** Gabungan kedua jurnal: 8 closed, WR 50%, avg win 2R, avg loss 1R → expectancy gabungan?
**A:** 0,5×2 + 0,5×(−1) = **+0,5R per trade**.
**Verifikasi:** dihitung dari `L61-audit.json` (gabungan: expectancy_R 0.5, total_R 4.0).
**Status: PASS ✅**
