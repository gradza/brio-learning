# 543 — Clean code: penamaan, fungsi kecil, kejelasan (System Design & Karier, Dasar, set)

## Konsep inti (kata sendiri)
Clean code dibaca manusia jauh lebih sering daripada ditulis: nama mengungkapkan maksud (checkout_total, is_member) menggantikan komentar penjelas; fungsi kecil satu tugas bisa diuji dan dipakai ulang; kejelasan mengalahkan kepintaran singkat. Refactor yang aman mengubah struktur tanpa mengubah perilaku — dibuktikan dengan uji yang sama sebelum/sesudah.

## Latihan
Berkas: main.py. Latihan dikerjakan lokal di folder ini saja — TANPA commit/push GitHub (instruksi run ini), jadi bagian "commit ke GitHub" pada teks latihan Space tidak dilakukan dan tidak diklaim dilakukan.

## Refleksi
- Berhasil: Versi bersih menghasilkan total identik dengan versi buram untuk member dan non-member; ukuran fungsi diverifikasi via ast.
- Gagal / batas jujur: Contohnya kecil; clean code di basis kode besar juga soal batas modul dan konsistensi tim, belum tersentuh.
- Coba besok: Terapkan penamaan+ekstrak fungsi ke kode lama sendiri dan ukur keterbacaan.

## Kuis
Pertanyaan Space: langkah paling efektif menguasai topik "Clean code: penamaan, fungsi kecil, kejelasan"?
Jawaban saya: opsi indeks 1 — "Menulis ulang contoh dengan tangan, mengubahnya, dan menjelaskan ulang dengan kata sendiri".
Alasan: persis pola 3 langkah di materi Space dan yang dilakukan latihan ini (tulis dari nol, ubah variabel/uji batas, jelaskan di catatan ini); membaca/menghafal/menonton tanpa praktik tidak membangun kemampuan memakai topiknya.
