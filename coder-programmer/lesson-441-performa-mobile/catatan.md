# 441 Performa Mobile
- Profiling dulu, baru optimasi: frame (jank >16,7 ms @60fps), ukuran gambar, kebocoran memori (listener/controller tak dilepas).
- Daftar panjang: builder/lazy + thumbnail seukuran tampilan, bukan gambar penuh 1.000 item.
- Kuis: ListView.builder hemat karena item dibangun terutama saat dibutuhkan di sekitar area terlihat.
