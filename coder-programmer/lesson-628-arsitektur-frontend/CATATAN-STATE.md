# Peta state aplikasi kecil
| Data | Jenis state | Alasan |
|---|---|---|
| Daftar produk dari API | Server | Sumber kebenaran di server, perlu cache + invalidasi |
| Tema gelap/terang | Klien | Preferensi lokal, tidak perlu server |
| Kata kunci pencarian + halaman | URL | Bisa dibagikan/dibookmark, tombol back bekerja |
| Isi keranjang sebelum login | Klien (persisten lokal) | Milik perangkat sampai sinkron |
Struktur: app/ (shell+routing), features/produk, features/keranjang, shared/ui, shared/api.
