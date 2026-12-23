# ADR-001 (revisi): Sesi di Redis

Masalah: API berjalan di tiga instance dan sesi yang disimpan lokal membuat pengguna terlempar keluar secara acak saat request berpindah instance; keluhan login ulang mencapai 40 per minggu. Kriteria keputusan: konsistensi sesi antar instance, latensi baca sesi di bawah 10 milidetik, dan beban operasional yang sanggup ditanggung tim kecil. Rekomendasi: simpan sesi di Redis dengan masa kedaluwarsa 24 jam, berdasarkan pengukuran latensi baca 2 milidetik pada uji beban 500 request per detik. Trade-off terbesar: Redis menjadi dependensi bersama yang ketersediaannya wajib dipantau, dan kegagalannya berdampak ke semua instance sekaligus.

(89 kata)

| Opsi | Konsistensi | Latensi | Operasional | Keputusan |
|---|---|---|---|---|
| Sesi lokal per instance | tidak konsisten | 0 ms | rendah | DITOLAK: akar masalah keluhan login ulang |
| Redis bersama | konsisten | 2 ms terukur | sedang (pantau 1 layanan) | DIPILIH |
| Sticky session load balancer | konsisten selama instance hidup | 0 ms | rendah | DITOLAK: sesi hilang saat instance restart/deploy |

Komentar mentoring:
1. Observasi: kalimat 'Redis lebih cepat' tanpa angka pembanding. Dampak: pembaca tidak bisa menilai apakah kecepatan itu cukup. Saran: tulis 'latensi baca sesi Redis terukur 2 ms vs 35 ms query database pada uji 500 rps'.
2. Observasi: alternatif yang dipertimbangkan tidak disebut. Dampak: pembaca mengira tidak ada pilihan lain dan mengulang perdebatan nanti. Saran: tambah tabel opsi termasuk sticky session beserta alasan penolakannya.
3. Observasi: konsekuensi operasional tidak ditulis. Dampak: tim on-call tidak tahu Redis kini dependensi kritis bersama. Saran: tulis 'kegagalan Redis berdampak ke semua instance; alert ketersediaan wajib aktif'.
