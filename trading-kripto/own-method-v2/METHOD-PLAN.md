# Own-Method v2 — Pembanding v1 (modul exit R/S + Fibonacci)

Per 25 Nov 2026. Disusun atas perintah Melatix (cron own-method-compose, Fase 2).
Keputusan Melatix 24 Nov 15:24 WIB: ide exit R/S + Fibonacci masuk v2, BUKAN v1.
Keputusan Melatix 25 Nov 06:06 WIB: v2 = exit saja; entry R/S+Fibo masuk v2.1.

## 0. Prinsip

v2 = v1 PERSIS (entry, screening, SL, sizing, risk — lihat
`../own-method/METHOD-PLAN.md`), yang berbeda HANYA modul exit.
v2 TIDAK BOLEH mengubah v1: ledger, method Space, dan cron v1 sepenuhnya terpisah.
Perbandingan v1 vs v2 dilakukan pada jendela backtest yang SAMA (Jan 2024–Okt 2025)
dan trade entry yang SAMA — hanya exit yang disimulasikan ulang.

Alasan menguji exit R/S + Fibo (dari kurikulum):
- L58: Fib extension 127,2/161,8/261,8 untuk target price discovery (161,8% TIDAK
  tercapai di contoh BTC Okt 2025 — target Fib bukan jaminan).
- L-track S/R: zona, bukan garis; S/R flip; level terdekat adalah tempat harga
  bereaksi — TP di level R/S terdekat menguji apakah "target di level" lebih
  baik dari "target di kelipatan R tetap".
- L59: retracement 0,5/0,618 (equilibrium/OTE) — exit saat harga retrace ke
  level itu menguji trailing berbasis struktur, bukan berbasis R tetap.

## 1. Sub-varian exit (diuji di backtest, semua dengan SL v1 yang sama)

Semua sub-varian memakai entry + SL v1 yang identik. R = |entry − SL|.

- **A — TP di R/S terdekat**: seluruh posisi keluar di level R/S terdekat
  searah trade (long: swing high H4 pertama di atas entry; short: swing low H4
  pertama di bawah entry; swing = fractal 5 H4). Bila jarak R/S < 0,5R dari
  entry, trade tidak diambil (target terlalu dekat, tidak bermakna).
- **B — Kombo "mana dulu"**: split 50/50. Separuh pertama keluar di mana dulu
  antara TP1 v1.1 (1,5R) dan level R/S terdekat; separuh kedua keluar di yang
  satunya (bila R/S kena dulu, sisa keluar di TP1 1,5R; bila TP1 kena dulu, sisa
  keluar di R/S). SL tetap; breakeven setelah separuh pertama keluar.
- **C1 — TP Fib extension 1,272**: TP1 = extension 127,2% dari leg H4
  (50%), TP2 = extension 161,8% (50%, sama seperti v1). Breakeven setelah TP1.
- **C2 — TP Fib extension 1,618 sebagai TP1**: TP1 = extension 161,8% (50%),
  TP2 = extension 261,8% (50%). Breakeven setelah TP1.
- **D1 — Exit retrace Fib 0,5**: TP1 = 2R (50%, sama seperti v1). Sisa 50%:
  keluar saat close 15M retrace ke Fib 0,5 dari gerakan entry → titik tertinggi
  sejak entry (long; cerminan untuk short), ATAU di TP2 Fib 161,8% bila tercapai
  duluan, ATAU SL-breakeven. Bila tidak ada pemicu dalam 7 hari: timeout.
- **D2 — Exit retrace Fib 0,618**: sama seperti D1, dengan level retrace 0,618.

Kombinasi pemenang (bila ada) boleh digabung, mis. B + D1, dan diuji sebagai
kandidat v2 final — dicatat sebagai sub-varian gabungan, bukan dipilih diam-diam.

## 2. Kriteria pemilihan v2

Pilih sub-varian (atau gabungan) dengan avg R OOS tertinggi DAN PF ≥ v1 DAN
MDD tidak lebih buruk dari v1 lebih dari 20%, dengan trade count ≥ 30.
Bila tidak ada sub-varian yang mengalahkan v1 secara jelas (CI tumpang tindih
lebar / hanya menang di IS), v2 = sub-varian terbaik dengan catatan jujur
"tidak terbukti lebih baik dari v1" dan forward test tetap jalan paralel
sebagai pembanding. JANGAN memilih maksimum grid lalu mengklaimnya pasti
lebih baik (caveat data-snooping dari laporan MK).

## 3. Hasil backtest sub-varian

Backtest 25 Nov 2026 (`v2_backtest.py`, `v2_backtest_results.json`).
Jendela Jan 2024–Okt 2025, 69 entry kontrol v1.1 yang sama untuk semua
varian (hanya exit disimulasikan ulang). Metrik putusan = OOS
(Jan–Okt 2025). Akuntansi varian memakai +0,75R untuk separuh pertama
di TP1 1,5R (benar) — lihat koreksi v1.1 di bawah.

| Varian | n (IS/OOS) | avg R ALL | avg R IS | avg R OOS | PF OOS | WR OOS | MDD OOS | t OOS | fee-adj OOS 0,02% / 0,04% |
|---|---|---|---|---|---|---|---|---|---|
| v1.1 tersimpan (bug, lihat bawah) | 69 (38/31) | +0,229 | +0,330 | +0,104 | 1,185 | 41,9% | 3,64R | 0,41 | +0,087 / +0,069 |
| **v1.1 terkoreksi** | 69 (38/31) | **+0,120** | **+0,219** | **−0,001** | 0,999 | 41,9% | 4,50R | −0,00 | −0,018 / −0,036 |
| A | 14 (10/4) | −0,056 | −0,199 | +0,301 | 2,204 | 75,0% | 1,00R | 0,69 | +0,216 / +0,132 |
| B | 69 (38/31) | +0,025 | +0,027 | +0,022 | 1,228 | 90,3% | 1,00R | 0,29 | +0,004 / −0,014 |
| C1 | 69 (38/31) | −0,025 | +0,059 | −0,127 | 0,825 | 25,8% | 8,11R | −0,43 | −0,145 / −0,162 |
| C2 | 68 (38/30) | −0,006 | +0,183 | −0,247 | 0,685 | 20,0% | 10,00R | −0,85 | −0,265 / −0,283 |
| D1 | 69 (38/31) | +0,091 | +0,155 | +0,012 | 1,021 | 41,9% | 3,89R | 0,05 | −0,006 / −0,024 |
| **D2 (v2 terpilih)** | 69 (38/31) | **+0,114** | **+0,190** | **+0,019** | 1,034 | 41,9% | 3,89R | 0,08 | +0,002 / −0,016 |
| B+D1 (gabungan) | 69 (38/31) | +0,026 | +0,033 | +0,006 | 1,060 | 90,3% | 1,00R | 0,08 | — |
| C1+D1 (gabungan) | 69 (38/31) | −0,033 | +0,052 | −0,148 | 0,797 | 25,8% | 8,16R | −0,51 | — |
| A-alt (diagnostik) | 54 (29/25) | −0,244 | −0,070 | −0,445 | 0,414 | 24,0% | 12,48R | −2,08 | — |
| B-alt (diagnostik) | 69 (38/31) | +0,027 | +0,056 | −0,009 | 0,979 | 54,8% | 3,45R | −0,05 | — |

Catatan per varian (detail di `BACKTEST-REPORT.md` §4–6):

- **A**: definisi literal "R/S terdekat" degeneratif — median jarak R/S
  0,10R; 55/69 trade terbuang karena < 0,5R; hanya 14 trade (4 OOS),
  gagal kriteria n ≥ 30.
- **B**: WR OOS 90,3% menipu — separuh pertama keluar di R/S debu
  (median 0,10R; 55/69 outcome total ≤ 0,1R), sisa hampir selalu BE;
  fee-adj OOS 0,04% negatif.
- **C1/C2**: target Fib terlalu jauh — SL naik 37 → 47/49, OOS negatif,
  MDD membengkak.
- **D1/D2**: retrace mengubah BE (0R) jadi sisa kecil positif (D2:
  rata-rata sisa 0,74R) tapi memotong runner (mis. UNI OOS timeout
  2,76R → retrace 1,07R). D2 > D1 di semua periode.
- **Gabungan**: B+D1 dan C1+D1 lebih buruk dari komponennya.
- **A-alt/B-alt** (diagnostik, R/S = swing terakhir bukan terdekat):
  A-alt OOS −0,445R — ide exit R/S gagal di kedua definisi level.

**Koreksi v1.1 (temuan selama verifikasi).** `backtest.py` membukukan
separuh pertama TP1 sebagai +1,0R (nilai v1.0, TP1 2R), padahal TP1 v1.1
= 1,5R × 50% = +0,75R. Semua 30 trade TP1-hit kelebihan catat +0,25R
(bukti: trade ARB pertama — r2 = 2,9957, tersimpan 2,4978 = 1,0 +
0,5×2,9957, benar 2,2478). v1.1 terkoreksi: IS +0,219R, OOS −0,001R,
ALL +0,120R, PF OOS 0,999, fee-adj OOS −0,018/−0,036R. Entry ke-69
tidak berubah (kill-switch identik di kedua pembukuan — dicek
event-per-event; maks-paralel tidak pernah mengikat). Implikasi: tidak
ada kombinasi grid yang lolos kriteria OOS > 0 bila dihitung benar;
status v1.1 "LANJUT BERSYARAT" harus ditinjau ulang. `backtest.py`
tidak diubah di sini — perbaikan dilaporkan ke parent.

**Perbandingan langsung v1.1 (terkoreksi) vs D2:** avg R ALL +0,120 vs
+0,114; IS +0,219 vs +0,190; OOS −0,001 vs +0,019; PF OOS 0,999 vs
1,034; MDD OOS 4,50R vs 3,89R; fee-adj OOS −0,018/−0,036 vs
+0,002/−0,016. Selisih semua dalam noise (t-stat OOS −0,00 vs 0,08).

## 4. Forward test

- Scanner sendiri (own-method-v2/), cron sendiri, cadence sama dengan v1
  (15 menit), durasi 1 minggu, paralel dengan v1. Evaluasi akhir 1 minggu
  kemudian (2 Des 2026 22:00 WIB).
- **Perubahan 25 Nov 23:56 WIB (perintah Melatix)**: universe top-30 → top-100 (sama dengan v1); forward test 25 Nov 08:31–23:56 berjalan di top-30, mulai 26 Nov 00:01 di top-100. Evaluasi 2 Des harus mencatat perubahan ini.
- **Perubahan 26 Nov 01:11 WIB (perintah Melatix)**: universe top-100 → top-200 (sama dengan v1), samakan dengan pool screening #1–#4. Forward test 26 Nov 00:01–01:01 berjalan di top-100; mulai run 01:16 WIB di top-200. Cek 24j no-signal 26 Nov 07:46 kini mencakup jendela campuran top-30/top-100/top-200; evaluasi 2 Des harus mencatat kedua perubahan ini.

## 5. Revisi

| Tanggal | Revisi | Alasan |
|---|---|---|
| 25 Nov 2026 | v2 awal (kerangka sub-varian) | — |
| 25 Nov 2026 | **v2 terpilih: D2** — TP1 1,5R (50%) + sisa exit retrace Fib 0,618 dari entry→extreme, atau TP2 Fib 161,8%, atau SL-BE; timeout 7 hari | Backtest 25 Nov 2026: D2 avg R ALL tertinggi di antara varian (n≥30) +0,114R, positif di IS (+0,190) dan OOS (+0,019) dengan PF > 1 di keduanya, MDD OOS 3,89R (lebih baik dari v1.1 terkoreksi 4,50R). **Catatan jujur: D2 tidak terbukti lebih baik dari v1.1 terkoreksi** (selisih OOS +0,020R, t=0,08 = noise); v2 adalah pembanding forward test, bukan perbaikan. B tidak dipilih meski OOS nominal +0,022R — selisih 0,003R dari D2 adalah noise, sementara IS/ALL B jauh lebih buruk (+0,027/+0,025 vs +0,190/+0,114). A tidak dipilih (n=14, definisi degeneratif). C1/C2 dan gabungan negatif OOS. Caveat data-snooping: OOS dipakai memilih di antara 8 varian + 2 gabungan + 2 diagnostik — forward test adalah validasi sebenarnya. |
| 25 Nov 2026 | Temuan koreksi v1.1 (dicatat, belum diperbaiki di `backtest.py`) | Selama verifikasi reproduksi: `backtest.py` membukukan separuh pertama TP1 sebagai +1,0R (sisa v1.0), padahal TP1 v1.1 = 1,5R × 50% = +0,75R — 30 trade TP1-hit kelebihan catat +0,25R. v1.1 terkoreksi: IS +0,219R, OOS −0,001R (bukan +0,330/+0,104R). Perbaikan `backtest.py` + tinjau ulang status v1.1 diserahkan ke parent. |
