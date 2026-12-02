# L69 Kuis Ronde 2 (baru)
Q1: Apa risiko bila cache tidak dihapus saat data DB berubah?
A1: Data basi (stale): pengguna terus menerima harga lama. Terverifikasi ronde2-test.js.
Q2: Apa itu pola cache-aside?
A2: Aplikasi cek cache dulu; miss -> baca DB lalu isi cache; update -> hapus cache.
Q3: Apa itu cache stampede?
A3: Banyak request bersamaan saat cache kedaluwarsa, semua menghantam DB sekaligus.
