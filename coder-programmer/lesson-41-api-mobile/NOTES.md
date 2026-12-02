# L41 — Mengambil Data API di Aplikasi Mobile (Mobile)
# Ringkasan materi: permintaan jaringan di Flutter asinkron dengan Future (mirip
# Promise di JS); kelola 3 keadaan: loading (CircularProgressIndicator), sukses
# (ListView), error (pesan jelas + tombol coba lagi). Parsing JSON sebaiknya ke
# model (User), bukan Map mentah. Uji dengan koneksi lambat/tanpa koneksi.
# Latihan (main.dart): Future<List<Pengguna>> ambilPengguna() + FutureBuilder dengan
# ketiga keadaan; model Pengguna dari JSON.
# Batasan jujur: Flutter/Dart TIDAK terpasang di VM — main.dart tidak dikompilasi.
# Ketiga keadaan disimulasikan nyata di r1_simulasi.py (requests ke API yang sama):
# loading -> sukses 10 pengguna; error 404 -> pesan + coba lagi -> sukses.
# Kuis Space: saat data belum dimuat tampilkan indikator loading (jawaban benar).

# L41 Review 2 — "Katalog Produk" (Flutter, dummyjson.com/products).
# Produk.fromJson (nested JSON), ListView gambar+nama+harga+kategori, FutureBuilder
# dengan Future yang dibuat SEKALI di initState (bukan di build, agar rebuild
# tidak memanggil API berulang), loading, error non-200/timeout 8 detik + tombol
# "Coba Lagi", pencarian lokal + pesan "Produk tidak ditemukan", pull-to-refresh,
# halaman detail. Flutter tidak terinstal -> logika yang sama dibuktikan lewat
# API nyata di review2_simulasi.py (100 produk, pencarian 'laptop' ketemu 2, 404 +
# timeout ditangani) + cek statis main.dart.
# Kuis Review 2: Future dibuat sekali di initState agar tidak dipanggil ulang
# setiap rebuild (jawaban benar).

# L41 Review 3 — "Penjelajah Postingan" (100 postingan + pencarian + detail komentar).
# Model Post + Comment, Future SEKALI di initState di kedua halaman, FutureBuilder
# loading/error + 'Coba Lagi'/data kosong, pull-to-refresh, halaman detail
# mengambil komentar. Verifikasi API nyata: 100 postingan; pencarian 'sunt' = 7;
# pencarian kosong -> pesan; refresh ulang data sama; komentar post 1 = 5;
# 404 + timeout ditangani.
# Kuis Review 3: memanggil API di build() -> API dipanggil ulang tiap rebuild,
# boros kuota, lambat, data berkedip (jawaban benar).
