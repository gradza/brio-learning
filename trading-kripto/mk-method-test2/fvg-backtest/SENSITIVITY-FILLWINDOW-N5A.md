# Sensitivitas Fill Window — Lanjutan N-5a / N-5a+1H

**Tanggal:** 28 Nov 2026 ~10:10 WIB. **Status:** selesai.
**File data:** `sensitivity_fillwindow_n5a.json` (hasil lengkap + semua trade),
runner `sensitivity_fillwindow_n5a.py` (salinan `sensitivity_fillwindow.py`,
hanya daftar kombinasi diganti). **Tidak ada file yang ditimpa**
(`SENSITIVITY-FILLWINDOW.md`, `sensitivity_fillwindow.json`, `REPORT.md`,
`fvg_results.json` utuh).

## Kenapa sensitivitas ini ada

Screenshot chart PDF yang lebih jelas (28 Nov 10:05 WIB, 3 halaman lengkap)
mengoreksi pengukuran zona 4H FVG menjadi **~155,500–156,400** (~90 pip;
pengukuran 09:44 dari screenshot HP blur, 156,30–156,90, salah) dan
menunjukkan zona itu terbentuk di sekitar **SATU candle displacement besar**,
bukan kaki multi-candle panjang. Strict 3-candle vs void **masih belum bisa
dipisahkan dari gambar** (celah 3 candle adalah kasus batas dari void).
Bila PDF ternyata strict, varian PDF-murni adalah **N-5a (bukan N-5b)** —
dan N-5a/N-5a+1H belum pernah diuji di window 4 jam/12 jam. Sensitivitas
ini menutup celah itu supaya keputusan forward test terlindungi di kedua
pembacaan.

Metode identik dengan sensitivitas sebelumnya: hanya `E.FILL_WINDOW` yang
diubah (4 → 16 → 48 candle 15M = 1 jam → 4 jam → 12 jam); engine, data
(Binance 15 simbol, IS 2024 / OOS Jan–Okt 2025), fee 0,04%, dan semua
aturan lain tetap. Baseline 1 jam disalin dari `fvg_results.json`
(tidak dihitung ulang) dan terverifikasi cocok dengan REPORT.md.

Target pra-daftar: OOS avg R ≥ +0,10 **dan** PF ≥ 1,2 **dan** n ≥ 30
**dan** fee-adj OOS 0,04% > 0 **dan** IS avg R > 0.

## Hasil — N-5a dan N-5a+1H × window

| Kombinasi | Window | IS avg R (n) | OOS avg R | PF OOS | n OOS | WR | t-stat | fee-adj | sinyal/hari | fills | expired | invalidated | anchor_inv | MDD OOS | Vonis |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N-5a | 1h | +0,197 (404) | +0,072 | 1,102 | 353 | 28,6% | 0,79 | +0,035 | 1,16 | 757 | 409 | 61 | 1087 | 22,9R | **GAGAL** (avgR, PF) |
| N-5a | 4h | +0,235 (471) | +0,092 | 1,131 | 422 | 28,9% | 1,09 | +0,054 | 1,39 | 893 | 223 | 71 | 1084 | 27,7R | **GAGAL** (avgR, PF) |
| N-5a | 12h | +0,264 (506) | +0,134 | 1,193 | 451 | 29,9% | 1,62 | +0,096 | 1,48 | 957 | 109 | 72 | 1084 | 30,9R | **GAGAL** (PF 1,193 < 1,20) |
| N-5a+1H | 1h | +0,178 (222) | −0,038 | 0,948 | 185 | 26,0% | −0,31 | −0,078 | 0,61 | 407 | 225 | 28 | 1098 | 25,6R | **GAGAL** |
| N-5a+1H | 4h | +0,167 (259) | +0,083 | 1,118 | 226 | 28,8% | 0,72 | +0,042 | 0,74 | 485 | 125 | 33 | 1094 | 18,0R | **GAGAL** (avgR, PF) |
| N-5a+1H | 12h | +0,236 (280) | +0,101 | 1,145 | 236 | 29,2% | 0,89 | +0,060 | 0,78 | 516 | 59 | 35 | 1094 | 19,6R | **GAGAL** (PF) |

## Jawaban atas pertanyaan tugas

### Apakah N-5a LOLOS di 4 jam? TIDAK.

N-5a@4h: OOS avg R **+0,092** (target ≥ +0,10 — gagal tipis) dan PF
**1,131** (target ≥ 1,2 — gagal jelas), t-stat 1,09 (tidak signifikan).
Window 4 jam memperbaiki N-5a dari 1 jam (+0,072 → +0,092; PF 1,102 →
1,131) tapi **tidak cukup untuk lolos**. N-5a+1H@4h juga gagal (+0,083 /
PF 1,118).

Di 12 jam N-5a lolos avg R (+0,134) tapi **tetap gagal PF 1,193 vs 1,20
— selisih 0,007, alias near-miss yang sama polanya seperti N-5b di 1 jam**.
N-5a+1H@12h lolos avg R (+0,101, pas di ambang) tapi gagal PF 1,145.
Tidak ada kombinasi/window di sini yang lolos formal.

### Perbandingan langsung N-5a vs N-5b di window 4 jam

| | N-5a@4h | N-5b@4h | Selisih (N-5b − N-5a) |
|---|---|---|---|
| IS avg R (n) | +0,235 (471) | +0,044 (439) | IS justru N-5a lebih baik |
| OOS avg R | +0,092 | **+0,205** | **+0,113** |
| PF OOS | 1,131 | **1,310** | **+0,179** |
| n OOS | 422 | 408 | −14 (N-5a lebih banyak trade, kualitas lebih buruk) |
| total R OOS | +38,8R | +83,8R | **+45,0R** |
| t-stat OOS | 1,09 | 2,34 | N-5b signifikan, N-5a tidak |
| fee-adj OOS | +0,054 | +0,170 | +0,116 |
| ex-top-10 avg R OOS | +0,021 | **+0,135** | edge N-5b tersebar luas; edge N-5a hampir seluruhnya dari 10 trade teratas |
| MDD OOS | 27,7R | 23,2R | N-5b lebih kecil |

**Void menang jelas di 4 jam, di semua ukuran OOS.** Yang menarik: kesenjangan
justru MEMBESAR dibanding 1 jam — di 1 jam selisih avg R N-5b vs N-5a hanya
+0,051 (+0,123 vs +0,072); di 4 jam menjadi +0,113. Satu-satunya ukuran yang
dimiliki N-5a adalah IS (+0,235 vs +0,044) — tapi IS bukan ukuran seleksi
(keputusan memakai OOS), dan IS N-5b yang rendah itu sudah diketahui sejak
backtest awal (N-5b IS +0,046).

## Temuan tambahan

1. **Window panjang membantu N-5a juga, tapi lebih lemah daripada di N-5b.**
   Trade marginal 1h→4h: N-5a +0,192R/trade (69 trade, +13,26R) vs N-5b
   +0,545R/trade. N-5a+1H +0,630R/trade (41 trade) — angka besar, tapi
   dari basis negatif (−0,038 → +0,083): fill belakangan menyelamatkan
   kombinasi ini dari minus, bukan menjadikannya bagus. Marginal 4h→12h
   N-5a +0,746R/trade (29 trade, +21,62R) — kuat tapi sampel kecil, dan
   tetap tidak menembus PF 1,2.
2. **Window panjang TIDAK menaikkan invalidasi** (pola sama seperti
   sensitivitas pertama): N-5a invalidated 61 → 71 → 72; anchor_invalidated
   1087 → 1084 → 1084 (datar). Expired runtuh 409 → 223 → 109 — expiry
   berubah jadi fill.
3. **IS dan OOS searah di N-5a** (IS +0,197 → +0,235 → +0,264 seiring
   window) — tidak ada kontradiksi IS/OOS. N-5a+1H IS sedikit turun di 4h
   (+0,178 → +0,167) lalu naik di 12h (+0,236).
4. **Robustness N-5a rapuh.** Ex-top-10 OOS: N-5a@4h +0,021 (vs +0,092
   keseluruhan); N-5a+1H@4h **−0,052** — tanpa 10 trade teratas, rata-ratanya
   negatif. Bandingkan N-5b@4h ex-top-10 +0,135. Simbol negatif OOS:
   N-5a@4h 4/15, N-5a+1H@4h 7/15, N-5b@4h 3/15.

## Implikasi untuk keputusan forward test

- **Rekomendasi forward test TIDAK berubah di kedua pembacaan.**
  Di window 4 jam (window yang direkomendasikan), set forward test tetap
  B-5d, B-5d+1H, N-5b, N-5b+1H. N-5a/N-5a+1H **tidak masuk** — bahkan bila
  PDF ternyata strict dan N-5a adalah "versi PDF-murni", ia tetap varian
  yang lebih lemah (gagal target di 4 jam, edge terkonsentrasi di top-10).
- **Window 4 jam tetap rekomendasi.** N-5a@12h yang nyaris lolos (PF 1,193)
  tidak mengubah ini: 12 jam sudah ditolak sebagai window (tidak ada imbalan
  vs 4 jam untuk kombinasi rekomendasi; zona setengah hari dianggap basi),
  dan near-miss PF 0,007 adalah noise.
- **Celah sudah tertutup:** apa pun pembacaan definisi FVG di PDF (strict
  atau void), angka backtest + sensitivitas untuk varian PDF-murni di window
  4 jam kini tersedia — dan di kedua pembacaan, void (N-5b) adalah yang
  lolos, strict (N-5a) yang tidak.
- Kejujuran: selisih PF N-5a@12h (1,193 vs ambang 1,20) sangat kecil dan
  bisa berbalik dengan data tambahan — tapi itu tidak relevan untuk
  keputusan, karena window 12 jam bukan yang diusulkan dan N-5a@4h
  (window yang diusulkan) gagal dengan jarak yang lebih jelas
  (avg R −0,008 di bawah ambang, PF −0,069 di bawah ambang).
