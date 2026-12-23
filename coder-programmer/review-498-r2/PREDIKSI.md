# Prediksi tertulis (ditulis sebelum timer dijalankan)

n = 5000 email unik ternormalisasi (lower + strip), kecuali duplikat yang disisipkan.

| Skenario | Prediksi O(n²) naive | Prediksi Set O(n) |
|---|---|---|
| Duplikat di posisi ke-2 (indeks 1 mengulang indeks 0) | Early exit: hanya ~1 perbandingan, tercepat dari semua skenario naive, bisa menyaingi/mengalahkan Set karena Set tetap membayar hashing + alokasi set | ~2 insert lalu ketemu; tetap sangat cepat, overhead alokasi set terasa di n sekecil ini |
| Duplikat di posisi terakhir (indeks 4999 mengulang indeks 0) | Worst case praktis: ~12,5 juta perbandingan (n(n-1)/2) sebelum ketemu di akhir; jauh paling lambat bersama skenario tanpa duplikat | ~5000 insert/lookup, tetap milidetik; menang telak |
| Tidak ada duplikat | Worst case penuh: tepat n(n-1)/2 = 12.497.500 perbandingan, tidak pernah early exit; setara/lebih lambat dari skenario terakhir | ~5000 insert, memori set penuh 5000 entri; menang telak |

Trade-off memori yang diprediksi: naive O(1) memori tambahan (hanya indeks loop),
Set O(n) — menyimpan semua email ternormalisasi yang sudah dilihat
(ribuan string + overhead tabel hash), ditukar dengan waktu linear.
