# 566 PostgreSQL EXPLAIN & Index
## Konsep
EXPLAIN ANALYZE menjalankan query + rencana & waktu nyata; Seq Scan di tabel besar = baca semua untuk sedikit baris. Index B-tree seperti indeks buku; paling berguna untuk filter/join/sort; gabungan (pelanggan_id, dibuat_pada) untuk filter+urut, kolom kesetaraan dulu. Biaya: INSERT/UPDATE lebih lambat + disk. Ukur -> tambah satu index -> ukur lagi; tabel kecil Seq Scan justru tercepat.
## Latihan & uji
`main.py`: 10.000 baris, EXPLAIN QUERY PLAN + timing 50x sebelum/sesudah index gabungan; assert planner beralih ke index. `query.sql`: versi PostgreSQL-nya.
## Refleksi
Index bukan gratis; indeks semua kolom = pajak tulis permanen.
## Kuis
"Efek samping banyak index?" Jawaban: **INSERT/UPDATE lebih lambat + disk lebih banyak** (indeks 2).
## Catatan jujur
PostgreSQL/psql TIDAK terpasang; dijalankan SQLite (EXPLAIN QUERY PLAN, bukan EXPLAIN ANALYZE Postgres) sebagai analogi planner+index yang jujur. Angka timing SQLite, bukan Postgres.
