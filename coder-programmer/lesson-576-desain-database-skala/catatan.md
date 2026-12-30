# 576 Desain Database Skala Besar
## Konsep
Urutan murah dulu: index tepat + ambil kolom/baris seperlunya (banyak masalah selesai di sini). OFFSET besar membaca+membuang ribuan baris dan bergeser saat data baru masuk; cursor pagination memakai nilai baris terakhir sebagai penanda, melompat lewat index, halaman stabil. Berikutnya cache (sering dibaca jarang berubah), read replica (sebar baca, sadar lag), sharding pilihan terakhir (query lintas shard/transaksi rumit).
## Rancangan latihan (1 juta pesanan)
Index (dibuat_pada DESC, id DESC); query cursor di `query.sql`. Cache daftar populer saat baca mendominasi & data jarang berubah; read replica bila baca tetap menekan primary sesudah index+cache; sharding hanya bila satu mesin tak cukup tulis/simpan.
## Latihan & uji
`main.py`: 20.000 baris SQLite, halaman 1 -> sisip data baru -> halaman 2 via cursor: tanpa tumpang tindih, planner pakai index.
## Refleksi
Setiap langkah skala punya biaya; jangan lompat ke sharding.
## Kuis
"Keunggulan cursor vs OFFSET besar?" Jawaban: **melompat langsung lewat index dan halaman stabil saat data baru masuk** (indeks 1).
## Catatan jujur
SQLite analogi (bukan PostgreSQL 1 juta baris); query Postgres di query.sql tidak dijalankan.
