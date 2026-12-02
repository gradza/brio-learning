# L37 — ORM dan Migrasi Database (Backend & API)
# Ringkasan materi: ORM memetakan tabel ke class/objek (User.findMany() vs SELECT manual);
# relasi didefinisikan di model; migrasi = file SQL berversi yang mengubah skema secara
# terkontrol dan dapat diulang; alur: ubah model -> buat migrasi -> jalankan lokal ->
# uji -> commit. Waspada N+1 query.
# Latihan (r1_orm.py + r1_migrasi_001.sql + r1_blog.db): ORM mini di atas sqlite3 —
# model User/Post, migrasi 001, seed 3 pengguna x 1 postingan, query findMany include posts.
# Hasil: 3 users, 3 posts, tiap user tepat 1 post. Assert lolos.
# Batasan jujur: bukan Prisma/Sequelize sungguhan (instalasi berat dihindari); konsep
# ORM, migrasi, seed, dan relasi dibuktikan nyata lewat sqlite3.
# Kuis Space: fungsi utama migrasi = mengubah skema database secara terkontrol dan
# dapat diulang (jawaban benar).

# L37 Review 2 — Migrasi 002.
# bio (nullable) + is_active (default 1) di users; tabel comments (FK post+user);
# categories + post_categories (many-to-many). Rollback 002 diuji (drop tabel baru
# + drop kolom) lalu migrasi diterapkan ulang. Seed: Ani/Budi aktif + Citra
# non-aktif; 2 postingan aktif x 2 komentar + kategori; query ORM menampilkan
# postingan + penulis + kategori + jumlah komentar, HANYA pengguna aktif
# (postingan Citra tidak muncul).
# Kuis Review 2: perubahan manual pada tabel produksi tanpa migrasi = tidak
# terlacak, tidak bisa diulang, dan berisiko tidak sinkron (jawaban benar).

# L37 Review 2 — pelajaran tambahan: menggabungkan DUA relasi one-to-many dalam
# satu query menimbulkan perkalian kartesian (2 komentar x 2 kategori = 4 baris,
# GROUP_CONCAT berduplikat, COUNT membengkak). Perbaikan: COUNT(DISTINCT ...) +
# GROUP_CONCAT(DISTINCT ...), atau pisahkan jadi dua query seperti ORM sungguhan.

# L37 Review 3 — Evolusi skema: migrasi 003 (di atas DB ronde 2).
# Post.category_id (FK) + is_published (default 0) + published_at (nullable).
# Rollback 003 diuji lalu migrasi diterapkan ulang. Seed: 2 kategori baru
# (Gadget, Panduan), 2 pengguna (Dewi, Eko), 3 postingan (2 published +
# published_at, 1 draf), tiap postingan published >= 1 komentar. Query ORM
# (eager loading tanpa JOIN manual): postingan published + kategori + penulis +
# jumlah komentar, urut published_at desc — Panduan Migrasi (1 komentar) lalu
# Review Laptop Baru (2 komentar); draf tidak muncul.
# Kuis Review 3: perbaiki tipe data di production -> buat migrasi BARU, bukan
# edit migrasi lama (jawaban benar).
