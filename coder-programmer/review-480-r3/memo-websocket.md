# Polling vs WebSocket

| Aspek | Polling 5d | WebSocket |
|---|---|---|
| Latensi notifikasi | ~2,5 detik rata-rata (maks 5) | <0,2 detik |
| Beban server (10rb pengguna) | 2.000 req/detik terus-menerus, ~4 server kecil | 10rb koneksi idle, ~2 server kecil |
| Kompleksitas | rendah: HTTP biasa, stateless | sedang: koneksi persisten, reconnect, heartbeat |
| Risiko kegagalan | lonjakan serempak (thundering herd) | koneksi putus massal saat deploy, perlu backoff |

Memo (109 kata): Rekomendasi: pakai WebSocket untuk notifikasi. Konteks: 10.000 pengguna aktif membutuhkan notifikasi yang terasa seketika, dan product manager membatasi biaya server sementara engineer membatasi kompleksitas operasional. Bukti: polling tiap 5 detik menghasilkan 2.000 request per detik terus-menerus (sekitar 4 server kecil) dengan latensi rata-rata 2,5 detik, sedangkan WebSocket menahan 10.000 koneksi idle di sekitar 2 server kecil dengan latensi di bawah 0,2 detik. Risiko utama pilihan ini adalah kompleksitas koneksi persisten: reconnect dengan backoff, heartbeat, dan penanganan deploy tanpa memutus semua klien sekaligus. Kriteria peninjauan ulang: evaluasi setelah 3 bulan atau bila koneksi bersamaan melewati 50.000, biaya server notifikasi melewati anggaran yang disepakati, atau tingkat error koneksi di atas 1%.

Komentar mentoring:
1. Klaim 'lebih modern' pada draf junior tidak menjawab kriteria apa pun. Dampak: Pembaca pengambil keputusan tidak bisa menimbang biaya vs latensi. Saran: Ganti dengan angka: request per detik polling vs koneksi idle WebSocket pada 10rb pengguna.
2. Klaim 'lebih cepat' tanpa satuan dan pembanding. Dampak: PM tidak tahu apakah kecepatannya sepadan dengan biaya operasional. Saran: Tulis latensi terukur/estimasi kedua pilihan dan asumsi jumlah penggunanya.
3. Tidak ada risiko atau kondisi peninjauan ulang. Dampak: Keputusan terlihat permanen padahal skala bisa berubah. Saran: Tambahkan risiko utama WebSocket dan ambang terukur untuk meninjau ulang.
