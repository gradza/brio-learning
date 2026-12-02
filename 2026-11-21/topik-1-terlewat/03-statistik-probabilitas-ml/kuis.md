# Kuis — Statistik dan Probabilitas untuk ML (3 soal)

## Soal 1
Data gaji: `[5, 6, 6, 7, 7, 8, 100]` (juta rupiah). Ukuran tengah mana yang paling jujur menggambarkan "gaji tipikal", dan mengapa?
- A. Mean, karena memakai semua data
- B. Median, karena tidak terpengaruh outlier 100
- C. Mode, karena 6 dan 7 paling sering muncul
- D. Standar deviasi, karena mengukur penyebaran

**Jawaban: B**
**Alasan:** Mean ikut terseret outlier (mean ≈ 19,9 padahal 6 dari 7 orang bergaji 5–8). Median = 7, jauh lebih mewakili mayoritas. Inilah alasan median dipakai untuk data miring seperti gaji.

## Soal 2
Dalam distribusi normal, kira-kira berapa persen data yang berada dalam mean ± 1 standar deviasi?
- A. ~50%
- B. ~68%
- C. ~95%
- D. ~99,7%

**Jawaban: B**
**Alasan:** Aturan empiris 68-95-99,7: ~68% dalam ±1σ, ~95% dalam ±2σ, ~99,7% dalam ±3σ.

## Soal 3
Korelasi Pearson antara penjualan es krim dan kasus tenggelam adalah +0,85. Kesimpulan yang benar adalah…
- A. Es krim menyebabkan orang tenggelam
- B. Ada hubungan linear positif yang kuat, tapi korelasi bukan bukti sebab-akibat (faktor ketiganya: musim panas)
- C. Korelasi 0,85 berarti 85% kasus tenggelam disebabkan es krim
- D. Korelasi tidak bermakna apa-apa

**Jawaban: B**
**Alasan:** Korelasi hanya mengukur hubungan linear, bukan kausalitas. Variabel ketiga (cuaca panas → lebih banyak orang berenang dan membeli es krim) menjelaskan keduanya.
