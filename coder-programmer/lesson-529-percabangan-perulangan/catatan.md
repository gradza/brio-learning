# 529 — Percabangan dan perulangan (Fondasi & Algoritma, Dasar, set)

## Konsep inti (kata sendiri)
if/elif/else memilih satu jalur berdasarkan kondisi boolean; urutan cabang penting karena yang pertama cocok yang jalan (FizzBuzz harus dicek sebelum Fizz/Buzz). for cocok saat jumlah iterasi diketahui/dari koleksi, while saat berhenti bergantung keadaan (Collatz). break/return menghentikan loop lebih awal. Jebakan: loop while tanpa perubahan menuju syarat berhenti = infinite loop.

## Latihan
Berkas: main.py. Latihan dikerjakan lokal di folder ini saja — TANPA commit/push GitHub (instruksi run ini), jadi bagian "commit ke GitHub" pada teks latihan Space tidak dilakukan dan tidak diklaim dilakukan.

## Refleksi
- Berhasil: grade, fizzbuzz, collatz_steps, first_over lulus assert termasuk batas 90/60 dan input invalid.
- Gagal / batas jujur: Awalnya rawan menaruh cek %3 sebelum %15 sehingga 15 jadi Fizz; urutan cabang diperbaiki dan dikunci assert.
- Coba besok: Coba nested loop untuk tabel perkalian dan loop dengan enumerate/zip.

## Kuis
Pertanyaan Space: langkah paling efektif menguasai topik "Percabangan dan perulangan"?
Jawaban saya: opsi indeks 1 — "Menulis ulang contoh dengan tangan, mengubahnya, dan menjelaskan ulang dengan kata sendiri".
Alasan: persis pola 3 langkah di materi Space dan yang dilakukan latihan ini (tulis dari nol, ubah variabel/uji batas, jelaskan di catatan ini); membaca/menghafal/menonton tanpa praktik tidak membangun kemampuan memakai topiknya.
