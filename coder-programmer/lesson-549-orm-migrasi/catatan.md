# 549 ORM dan Migrasi

## Konsep (kata sendiri)
ORM memetakan tabel ke objek (Product.create/find_all) tapi SQL tetap perlu dipahami (N+1). Migrasi berversi up/down membuat skema tereproduksi; rollback satu langkah lalu naik lagi diuji.

## Refleksi
ALTER DROP COLUMN butuh SQLite modern — terbukti jalan di sini.

## Kuis
Tujuan utama migrasi? Mencatat dan mereproduksi perubahan skema secara berversi (opsi indeks 1).

## Catatan jujur
SQLite in-memory + ORM mini buatan sendiri, bukan Sequelize/Postgres. Tanpa commit GitHub.
