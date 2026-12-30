# 569 Kotlin Null Safety & Data Class
## Konsep
val tak berubah (biasakan), var boleh berubah. Null safety: bawaan tak boleh null; `Tugas?` boleh kosong, akses safe call `?.`, cadangan Elvis `?:` — NPE runtime jadi peringatan compile. data class memberi equals/toString/copy otomatis. when = percabangan banyak kondisi yang mengembalikan nilai.
## Latihan & uji
`Main.kt`: data class Produk(stok nullable) + statusStok when+Elvis, uji stok 10/0/null. `main.py` mirror yang dijalankan+assert hasil sama.
## Refleksi
Nullable memaksa menangani kosong di titik yang benar, bukan berharap.
## Kuis
"Arti ? pada Tugas?" Jawaban: **boleh null dan harus diakses dengan aman** (indeks 1).
## Catatan jujur
kotlinc TIDAK terpasang; Kotlin tidak dikompilasi di sini, logika diverifikasi mirror Python.
