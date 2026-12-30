# 557 Evaluasi Model dan Overfitting

## Konsep (kata sendiri)
Latih untuk belajar, validasi untuk memilih, uji untuk penilaian akhir (jangan dipakai berulang mengambil keputusan). Overfitting: hafal noise, skor latih tinggi, validasi jauh lebih rendah. Akurasi menyesatkan saat tak seimbang — pakai precision/recall/confusion matrix.

## Refleksi
Membatasi max_depth adalah regularisasi paling sederhana; gap latih-uji lebih jujur daripada skor latih.

## Kuis
Tanda overfitting? Skor latih sangat tinggi tetapi skor validasi jauh lebih rendah (opsi indeks 1).

## Catatan jujur
Decision tree buatan sendiri stdlib pada data sintetis bernoise; sklearn/Iris tidak tersedia. Tanpa commit GitHub.
