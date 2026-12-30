# 538 — Navigasi dan routing mobile (Mobile, Dasar, set)

## Konsep inti (kata sendiri)
Navigasi mobile pada dasarnya tumpukan layar: push menaruh layar baru di atas, pop melepasnya dan bisa mengembalikan hasil ke layar sebelumnya. Parameter dikirim saat push (id detail). Named routes/deep link memberi alamat teks ke layar; guard memeriksa syarat (login) sebelum push diizinkan. Tombol back sistem = pop.

## Latihan
Berkas: main.dart, main.py. Latihan dikerjakan lokal di folder ini saja — TANPA commit/push GitHub (instruksi run ini), jadi bagian "commit ke GitHub" pada teks latihan Space tidak dilakukan dan tidak diklaim dilakukan.

## Refleksi
- Berhasil: main.dart Navigator push/pop berparameter ditulis; simulasi membuktikan stack, hasil pop, guard, dan larangan pop layar terakhir.
- Gagal / batas jujur: Sama seperti 537: flutter absen, Dart tidak dijalankan; yang teruji model stack-nya di Python.
- Coba besok: Coba named routes + onGenerateRoute dan deep link.

## Kuis
Pertanyaan Space: langkah paling efektif menguasai topik "Navigasi dan routing mobile"?
Jawaban saya: opsi indeks 1 — "Menulis ulang contoh dengan tangan, mengubahnya, dan menjelaskan ulang dengan kata sendiri".
Alasan: persis pola 3 langkah di materi Space dan yang dilakukan latihan ini (tulis dari nol, ubah variabel/uji batas, jelaskan di catatan ini); membaca/menghafal/menonton tanpa praktik tidak membangun kemampuan memakai topiknya.
