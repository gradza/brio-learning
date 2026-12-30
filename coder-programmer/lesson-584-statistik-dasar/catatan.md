# 584 — Statistik Dasar untuk Programmer: Rata-rata yang Menipu
Track: Python & Data | 26 Des 2026

## Konsep (kata sendiri)
Mean = rata-rata hitung, median = nilai tengah setelah diurutkan, modus = paling sering muncul; ketiganya menjawab pertanyaan berbeda. Satu outlier besar (gaji pemilik 120 juta) menarik mean ke 22,14 padahal anggota biasa ~6 (median). Sebaran sama penting: standar deviasi menunjukkan jarak dari mean, rentang interkuartil (IQR) melihat sebaran tengah tanpa banyak dipengaruhi outlier. Rata-rata respons 200ms bisa menyembunyikan ekor lambat — median/persentil lebih jujur.

## Latihan & uji
main.py: ringkas() menghitung mean/median/modus/min/max/pstdev/kuartil. Diuji gaji ber-outlier (mean 22,14 vs median 6), 20 angka menit belajar (median 45, IQR 30), dan respons server ber-outlier 5.000ms. Assert lulus. Angka mana paling mewakili? Median, karena distribusi miring oleh outlier; mean tetap berguna untuk total (mean x n).

## Kuis
Q: Mengapa median lebih mewakili gaji ber-outlier besar?
A: Median tidak banyak terpengaruh nilai ekstrem. Alasan: median hanya peduli posisi tengah, bukan besarnya nilai ujung.

## Refleksi
Satu angka ringkasan selalu bisa berbohong; pasangan pusat+sebaran (median+IQR) jauh lebih sulit menyesatkan.

## Catatan jujur
statistics stdlib sungguhan; 20 angka belajar adalah contoh buatan, bukan catatan pribadi asli. Lokal, tanpa commit GitHub.
