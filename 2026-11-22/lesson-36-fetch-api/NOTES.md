# L36 Review 2 — "Blog Mini + Komentar".
# 8 postingan (kartu judul + isi singkat), status "Memuat postingan...", error +
# tombol "Coba Lagi"; tiap kartu tombol "Lihat Komentar": fetch komentar,
# tampilkan jumlah + 2 pertama, toggle tampil/sembunyi, tombol dinonaktifkan +
# "Memuat komentar..." saat memuat, komentar di-cache (klik kedua tanpa fetch ulang).
# Verifikasi (review2_test.js, Node): 8 postingan nyata; komentar post 1 = 5;
# klik kedua tidak menambah panggilan jaringan; 404 ditangani via response.ok.
# Batasan jujur: halaman tidak dibuka di browser — logika yang sama diuji di Node
# + cek statis HTML/JS.
# Kuis Review 2: response.ok tetap perlu dicek karena fetch hanya menolak Promise
# saat gagal jaringan, sedangkan 404/500 tetap dianggap berhasil (jawaban benar).

# L36 Review 3 — "Postingan per Pengguna".
# Dropdown pengguna 1-10 + tombol; loading + tombol dinonaktifkan; response.ok
# dicek + Error manual; catch -> pesan error + 'Coba Lagi'; finally menyembunyikan
# loading. Hasil kosong (userId 999) -> 'Tidak ada postingan untuk pengguna ini.'
# Verifikasi Node: pengguna 1 & 2 masing-masing 10 postingan berbeda; 404 ditangani.
# Kuis Review 3: periksa response.ok dan lempar Error manual jika false
# (jawaban benar).
