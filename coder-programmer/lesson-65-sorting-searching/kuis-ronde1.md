# L65 Kuis Ronde 1 (Space)
Q: Mengapa binary search membutuhkan data yang sudah terurut?
A: Karena binary search membuang separuh data berdasarkan perbandingan dengan nilai tengah.
Verifikasi: pada ronde1.py, binary search membandingkan target dengan elemen tengah lalu
membuang separuh kiri/kanan — langkah itu hanya benar bila data terurut. Jika data acak,
elemen yang dibuang bisa berisi target. BENAR.
