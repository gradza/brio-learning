# Lesson 597 — GraphQL untuk Backend

Track: Backend & API. Latihan: schema GraphQL perpustakaan (Anggota,
Buku, Peminjaman) + dua query contoh: daftar buku yang sedang dipinjam
seorang anggota, dan detail satu buku beserta penulisnya.

## Yang dikerjakan

- `schema.graphql` — schema sungguhan: `Anggota` (dengan field turunan
  `peminjamanAktif`), `Buku`, `Peminjaman`, dan root `Query`.
- `main.py` (stdlib-only) — dua query contoh sebagai teks GraphQL plus
  resolver simulasi Python yang mengeksekusinya terhadap data contoh
  (2 anggota, 3 buku, 3 peminjaman, satu sudah kembali). Substitusi
  jujur: tidak ada server GraphQL; resolver ditulis manual per field,
  persis peran resolver di server sungguhan.

Hasil: query 1 untuk A1 (Sari) mengembalikan Laskar Pelangi dan Sapiens
beserta penulis + tanggal pinjam; A2 kosong karena bukunya sudah
kembali. Query 2 mengembalikan detail Bumi Manusia + Pramoedya Ananta
Toer + 1980. Assert nyata memeriksa keberadaan keempat tipe di schema
dan kedua hasil query. `python3 main.py` → PASS.

Catatan kapan GraphQL unggul dari REST: klien butuh bentuk data
bervariasi/berelasi (anggota → peminjaman → buku dalam satu request,
field persis yang diminta); REST tetap lebih sederhana untuk CRUD datar
dan caching HTTP.

## Kuis

"Tugas utama resolver pada GraphQL adalah..." Pilihan: 0 menggambar UI,
1 mengambil atau menghitung data untuk sebuah field, 2 mengenkripsi
koneksi, 3 mengompres respons HTTP.

**Jawaban: indeks 1 — mengambil atau menghitung data untuk sebuah
field.** Schema menyatakan bentuknya; resolver per field (mis.
`Anggota.peminjamanAktif` di atas) yang benar-benar mengambil data dari
database/API lain atau menghitungnya, dan mesin GraphQL merakit hasil
sesuai query klien.
