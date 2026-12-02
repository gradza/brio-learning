# NOTES.md — L22 "Database Relasional dan SQL Dasar" (Putaran 1)

- Track: Backend & API · Level: Pemula · XP: 50
- Sumber: (tidak ada sourceTitle/sourceUrl di JSON pelajaran ini)

## Ringkasan materi
1. **Database relasional** = tabel yang saling berhubungan; tiap tabel punya kolom bertipe jelas dan baris sebagai satu data; **primary key** = identitas unik tiap baris, **foreign key** = penghubung antar tabel (mis. `pesanan.pelanggan_id` → `pelanggan.id`).
2. **Perintah dasar SQL**: `SELECT` mengambil, `INSERT` menambah, `UPDATE` mengubah, `DELETE` menghapus; `WHERE` memfilter, `ORDER BY` mengurutkan, `LIMIT` membatasi; `JOIN` menggabungkan dua tabel dalam satu hasil.
3. **Normalisasi sederhana**: tiap fakta disimpan di satu tempat — nama pelanggan cukup sekali di `pelanggan`, `pesanan` hanya menyimpan id-nya; kalau nama berubah, cukup ubah satu baris.
4. **Hati-hati dengan `UPDATE`/`DELETE` tanpa `WHERE`** — bisa mengubah/menghapus seluruh tabel; biasakan coba `SELECT` dengan `WHERE` yang sama dulu, dan pakai transaksi untuk operasi multi-langkah.
5. **Foreign key menjaga integritas**: pesanan tidak bisa menunjuk pelanggan yang tidak ada (diverifikasi di bawah — insert `pelanggan_id=99` ditolak).

## Latihan — file & perintah
- File: `r1_toko.sql` (skema + data + 2 query latihan + query hitung baris) dan `r1_toko.py` (versi Python memakai modul `sqlite3` bawaan, membuat `r1_toko.db` yang sama).
- Skema: `pelanggan(id PK, nama, email UNIQUE)`, `produk(id PK, nama, harga CHECK >= 0)`, `pesanan(id PK, pelanggan_id FK, produk_id FK, jumlah, total)` — masing-masing diisi 4 pelanggan, 4 produk, 6 pesanan (di atas minimum 3 baris).
- Perintah:
  - `sqlite3 r1_toko.db < r1_toko.sql` (sqlite3 3.45.1)
  - `python3 r1_toko.py` (Python 3.12.3)
  - Verifikasi FK: `sqlite3 r1_toko.db "PRAGMA foreign_keys=ON; INSERT INTO pesanan VALUES (99, 99, 1, 1, 75000);"`

## Output verifikasi
- Jumlah baris: pelanggan 4, produk 4, pesanan 6. ✅
- **Query 1 — nama pelanggan + total pesanan > Rp100.000 (JOIN):**
  - Ayu: Rp250.000 (Tas Ransel)
  - Dedi: Rp250.000 (Tas Ransel)
  - Ayu: Rp150.000 (2× Buku Python)
  - (Budi Rp85.000, Citra Rp20.000, Budi Rp75.000 terfilter keluar — benar, karena ≤ 100.000.)
- **Query 2 — produk paling mahal:** `('Tas Ransel', 250000)` — benar, harga tertinggi dari 4 produk. ✅
- **Verifikasi FK:** insert pesanan dengan `pelanggan_id=99` ditolak: `Error: stepping, FOREIGN KEY constraint failed (19)` — foreign key aktif dan bekerja. ✅
- Hasil identik antara jalur CLI (`sqlite3`) dan Python (`r1_toko.py`).

---

# Putaran 2 — L22 "Database Relasional dan SQL Dasar" (reviewId 37)

- Tema baru: **Perpustakaan Mini** — fokus pada data yang hilang dan relasi tiga tabel.
- File: `review2_perpustakaan.sql` (skema + data + 3 query + hitung baris) dan `review2_perpustakaan.py` (versi Python, modul `sqlite3` bawaan, membuat `review2_perpustakaan.db` yang sama). Output mentah tersimpan di `review2_cli_output.txt` dan `review2_py_output.txt`.
- Skema: `anggota(anggota_id PK, nama, email UNIQUE)`, `buku(buku_id PK, judul, penulis, stok CHECK >= 0)`, `peminjaman(peminjaman_id PK, anggota_id FK, buku_id FK, tanggal_pinjam, tanggal_kembali, status CHECK IN ('dipinjam','dikembalikan'))`.
- Data: 5 anggota, 5 buku, 5 peminjaman. Sengaja: anggota **Eko** (id 5) belum pernah meminjam; buku **"Fisika Dasar"** (id 5) belum pernah dipinjam.
- Perintah: `sqlite3 review2_perpustakaan.db < review2_perpustakaan.sql` (sqlite3 3.45.1) dan `python3 review2_perpustakaan.py` (Python 3.12.3).

## Output verifikasi (identik CLI dan Python)
- Jumlah baris: anggota 5, buku 5, peminjaman 5. ✅
- **Q3 — JOIN tiga tabel, peminjaman aktif (status='dipinjam'), terlama dulu:**
  - Ayu — Belajar Python — 2026-11-05
  - Budi — Dasar-Dasar SQL — 2026-11-10
  - Citra — Belajar Python — 2026-11-15
  (2 peminjaman 'dikembalikan' terfilter keluar — benar.)
- **Q4 — LEFT JOIN + GROUP BY, jumlah pinjaman per anggota (termasuk 0):**
  - Ayu 2, Budi 1, Citra 1, Dedi 1, **Eko 0** ✅ (Eko muncul berkat LEFT JOIN; INNER JOIN akan menghilangkannya.)
- **Q5 — buku yang belum pernah dipinjam:** "Fisika Dasar" — Agus Prasetyo ✅
- **Verifikasi FK:** insert peminjaman dengan `anggota_id=99` ditolak (`FOREIGN KEY constraint failed (19)`); hapus anggota Ayu (id 1, masih punya pinjaman aktif) juga ditolak dengan error yang sama — foreign key aktif dan bekerja. ✅

## Penjelasan soal 6
- **Pertanyaan:** Apa risiko menghapus data anggota yang masih memiliki peminjaman aktif jika tidak ada aturan FOREIGN KEY?
- **Jawaban satu kalimat:** Baris peminjaman akan menjadi yatim (orphan) — `anggota_id` menunjuk ke anggota yang sudah tidak ada — sehingga laporan pinjaman aktif menampilkan peminjam yang tidak dikenal, buku tidak bisa dilacak kembali ke siapa, dan data menjadi tidak konsisten tanpa ada yang mencegahnya.
- (Bukti pendukung: dengan FK aktif, penghapusan seperti itu ditolak — lihat verifikasi FK di atas.)

## Kuis Putaran 2
- **Soal:** Kamu memiliki tabel pelanggan dan pesanan yang dihubungkan oleh pelanggan_id. Kamu ingin menampilkan semua pelanggan, termasuk yang belum pernah membuat pesanan sama sekali, beserta data pesanannya jika ada. Jenis JOIN manakah yang paling tepat digunakan?
- **Pilihan:** (0) INNER JOIN, karena hanya menampilkan baris yang cocok di kedua tabel · (1) LEFT JOIN dari tabel pelanggan ke tabel pesanan · (2) CROSS JOIN, karena menggabungkan semua kombinasi baris dari kedua tabel · (3) JOIN tanpa kondisi ON, agar semua pelanggan tetap muncul
- **Jawaban saya: indeks 1.** Penalaran: syaratnya "semua pelanggan, termasuk yang belum pernah memesan" — itu definisi LEFT JOIN dari tabel kiri (pelanggan): baris pelanggan tanpa pasangan di pesanan tetap muncul dengan kolom pesanan NULL. INNER JOIN (opsi 0) justru membuang pelanggan tanpa pesanan — persis kebalikan dari yang diminta, dan terbukti di Q4 di atas: Eko hanya muncul karena LEFT JOIN. CROSS JOIN (opsi 2) menghasilkan semua kombinasi (hasil kali kartesius), bukan pasangan yang benar. JOIN tanpa ON (opsi 3) juga menghasilkan produk kartesius, bukan hubungan berdasarkan pelanggan_id.
- **Cross-check dengan kunci di JSON:** tidak tersedia — `lessons-2026-11-21.json` hanya menyimpan kuis Putaran 1 (quizAnswer L22 = 0), kuis review baru hanya ada di Space. Jawaban di atas berdasarkan penalaran sendiri.

## Kuis
- **Soal:** Perintah SQL yang digunakan untuk mengambil data dari sebuah tabel adalah:
- **Pilihan:** (0) SELECT · (1) DELETE · (2) CREATE · (3) DROP
- **Jawaban saya: indeks 0 (SELECT).** Penalaran: mengambil/membaca data adalah operasi baca, dan kata kerja SQL untuk baca adalah `SELECT`. `DELETE` menghapus baris, `CREATE` membuat objek baru (tabel dsb.), `DROP` menghapus objek — ketiganya bukan perintah ambil data.
- **Cross-check dengan kunci di JSON:** cocok (quizAnswer = 0). ✅

---

# Putaran 3 — L22 "Database Relasional dan SQL Dasar" (reviewId 55)

- Tema baru: **Perpustakaan Mini, sudut berbeda dari Putaran 2** — tanpa kolom `status` (status "belum dikembalikan" ditentukan dari `tanggal_kembali IS NULL`), plus peminjaman yang sudah lewat batas 14 hari.
- File: `review3_perpustakaan.sql` (skema + data + 3 query + query tambahan lewat-14-hari + hitung baris) dan `review3_perpustakaan.py` (versi Python, modul `sqlite3` bawaan, membuat `review3_perpustakaan.db` yang sama). Output mentah tersimpan di `review3_cli_output.txt` dan `review3_py_output.txt`; bukti uji FK di `review3_fk_test.txt`.
- Skema: `anggota(anggota_id PK, nama, email UNIQUE)`, `buku(buku_id PK, judul, penulis, stok CHECK >= 0)`, `peminjaman(peminjaman_id PK, anggota_id FK, buku_id FK, tanggal_pinjam, tanggal_kembali NULL-able)`.
- Data baru (berbeda dari Putaran 2): 5 anggota (Fajar, Gita, Hadi, Joko, **Laras belum pernah meminjam**), 5 buku (Algoritma & Struktur Data, Matematika Diskrit, Basis Data Lanjut, Kecerdasan Buatan, **Statistika Terapan belum pernah dipinjam**), 6 peminjaman (4 dengan `tanggal_kembali` NULL; 2 sudah lewat 14 hari pada 2026-11-21: Fajar 20 hari, Gita 16 hari).
- Perintah: `sqlite3 review3_perpustakaan.db < review3_perpustakaan.sql` (sqlite3 3.45.1) dan `python3 review3_perpustakaan.py` (Python 3.12.3).

## Output verifikasi (identik CLI dan Python)
- Jumlah baris: anggota 5, buku 5, peminjaman 6. ✅
- **Q3a — JOIN tiga tabel, buku belum dikembalikan (`tanggal_kembali IS NULL`), terlama dulu:**
  - Fajar — Algoritma & Struktur Data — 2026-11-01
  - Gita — Matematika Diskrit — 2026-11-05
  - Hadi — Algoritma & Struktur Data — 2026-11-15
  - Joko — Algoritma & Struktur Data — 2026-11-19
  (2 peminjaman yang sudah kembali terfilter keluar — benar.)
- **Q3b-1 — LEFT JOIN + GROUP BY, jumlah pinjaman per anggota (termasuk 0):**
  - Fajar 2, Gita 2, Hadi 1, Joko 1, **Laras 0** ✅ (Laras muncul berkat LEFT JOIN; INNER JOIN akan menghilangkannya.)
- **Q3b-2 — buku yang belum pernah dipinjam:** "Statistika Terapan" — Maya Kusuma ✅
- **Q3c-1 — anggota paling aktif (GROUP BY + ORDER BY DESC):** Fajar 2, Gita 2 (seri di puncak), lalu Hadi 1, Joko 1.
- **Q3c-2 — buku paling sering dipinjam (GROUP BY + ORDER BY DESC):** "Algoritma & Struktur Data" 3 kali, sisanya masing-masing 1 kali.
- **Tambahan — peminjaman lewat 14 hari, belum dikembalikan:** Fajar — Algoritma & Struktur Data — 20 hari; Gita — Matematika Diskrit — 16 hari.
- **Verifikasi FK:** insert peminjaman dengan `anggota_id=99` ditolak: `Error: stepping, FOREIGN KEY constraint failed (19)` — foreign key aktif dan bekerja. ✅

## Penjelasan soal 4 (integritas referensial)
- **Pertanyaan:** Mengapa FOREIGN KEY menolak peminjaman dengan `anggota_id` yang tidak ada, dan apa risikonya jika constraint itu tidak ada?
- **Jawaban:** FOREIGN KEY menolak karena `anggota_id` di `peminjaman` wajib menunjuk ke baris yang benar-benar ada di `anggota` — `anggota_id=99` tidak ada, jadi database menjaga agar relasi tidak pernah menunjuk ke kekosongan. Tanpa constraint itu, peminjaman akan menjadi yatim: laporan pinjaman aktif menampilkan peminjam yang tidak dikenal, buku tidak bisa dilacak kembali ke siapa, dan data menjadi tidak konsisten tanpa ada yang mencegahnya — persis seperti yang dibuktikan error `FOREIGN KEY constraint failed (19)` di atas.

## Kuis Putaran 3
- **Soal:** Sebuah toko ingin menampilkan daftar SEMUA pelanggan, termasuk pelanggan yang belum pernah membuat pesanan sama sekali, beserta data pesanannya jika ada. Jenis JOIN manakah yang paling tepat digunakan?
- **Pilihan:** (0) INNER JOIN antara pelanggan dan pesanan · (1) LEFT JOIN dari tabel pelanggan ke tabel pesanan · (2) RIGHT JOIN dari tabel pelanggan ke tabel pesanan · (3) CROSS JOIN antara pelanggan dan pesanan
- **Jawaban saya: indeks 1.** Penalaran: syaratnya "SEMUA pelanggan, termasuk yang belum pernah memesan" — itu definisi LEFT JOIN dari tabel kiri (pelanggan): baris pelanggan tanpa pasangan di pesanan tetap muncul dengan kolom pesanan NULL. INNER JOIN (opsi 0) justru membuang pelanggan tanpa pesanan — kebalikan dari yang diminta, dan terbukti di Q3b-1 di atas: Laras (0 pinjaman) hanya muncul karena LEFT JOIN. RIGHT JOIN (opsi 2) dari pelanggan ke pesanan justru mempertahankan semua baris pesanan (tabel kanan), bukan semua pelanggan — arahnya terbalik. CROSS JOIN (opsi 3) menghasilkan semua kombinasi baris (hasil kali kartesius), bukan pasangan pelanggan–pesanan yang benar.
- **Cross-check dengan kunci di JSON:** tidak tersedia — `lessons-2026-11-21.json` hanya menyimpan kuis Putaran 1 (quizAnswer L22 = 0), kuis review baru hanya ada di Space. Jawaban di atas berdasarkan penalaran sendiri, diperkuat bukti eksekusi Q3b-1 di atas.
