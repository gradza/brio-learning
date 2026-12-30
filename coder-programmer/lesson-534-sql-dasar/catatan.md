# 534 — Database relasional dan SQL dasar (Backend & API, Dasar, set)

## Konsep inti (kata sendiri)
Database relasional menyimpan data di tabel berbaris-berkolom; primary key mengidentifikasi baris, foreign key menjaga rujukan antar tabel tetap valid. SQL deklaratif: SELECT/WHERE/ORDER BY mengambil, JOIN menggabungkan tabel lewat kunci, GROUP BY+COUNT/SUM mengagregasi. Nilai dari luar selalu lewat parameter (?) bukan tempel string, supaya tidak jadi SQL injection.

## Latihan
Berkas: main.py. Latihan dikerjakan lokal di folder ini saja — TANPA commit/push GitHub (instruksi run ini), jadi bagian "commit ke GitHub" pada teks latihan Space tidak dilakukan dan tidak diklaim dilakukan.

## Refleksi
- Berhasil: Skema dua tabel + JOIN/GROUP BY menghasilkan agregat tepat; FK menolak penulis_id hantu; injeksi string tidak mengembalikan baris.
- Gagal / batas jujur: Basis data in-memory hilang saat proses selesai — cocok untuk latihan, bukan penyimpanan permanen.
- Coba besok: Tambah UPDATE/DELETE, indeks, dan transaksi rollback.

## Kuis
Pertanyaan Space: langkah paling efektif menguasai topik "Database relasional dan SQL dasar"?
Jawaban saya: opsi indeks 1 — "Menulis ulang contoh dengan tangan, mengubahnya, dan menjelaskan ulang dengan kata sendiri".
Alasan: persis pola 3 langkah di materi Space dan yang dilakukan latihan ini (tulis dari nol, ubah variabel/uji batas, jelaskan di catatan ini); membaca/menghafal/menonton tanpa praktik tidak membangun kemampuan memakai topiknya.
