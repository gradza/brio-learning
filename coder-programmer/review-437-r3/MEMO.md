# Memo Arsitektur: Reservasi Lapangan (1 halaman)

Data: 8.000 DAU, Sabtu 3x lipat; pencarian jadwal 70% request & CPU puncak;
DB 45%; pembayaran atomik dengan kunci slot; notifikasi WA timeout provider
memperlambat request; tim 4 orang; deploy 2x/minggu; 1 insiden/bulan.

## Bottleneck: terbukti vs asumsi

| Klaim | Status | Dasar |
|---|---|---|
| Pencarian jadwal membebani CPU puncak | Terbukti | 70% request dan CPU puncak |
| Timeout WA memperlambat request pengguna | Terbukti | Teramati pada request |
| DB menjadi bottleneck | Asumsi lemah | DB baru 45%, belum jenuh |
| Sabtu 3x butuh microservice | Asumsi | 24.000 DAU-ekuivalen masih kecil |
| Pembayaran harus dipisah agar aman | Asumsi | Atomisitas justru terbantu satu DB |

## Skor kandidat ekstrak (manfaat - biaya; skala 1-5)

| Kandidat | Skala | Isolasi | Konsistensi(risiko) | Kompleksitas | Beban tim | Net |
|---|---|---|---|---|---|---|
| Pencarian jadwal | 5 | 3 | 3 | 4 | 4 | -3 |
| Pembayaran | 2 | 3 | 5 | 5 | 4 | -9 |
| Notifikasi WA | 3 | 5 | 1 | 2 | 2 | +3 |

## Keputusan: ekstrak satu — notifikasi; sisanya modular monolith

Notifikasi satu-satunya net positif: isolasinya tinggi (timeout provider
berhenti menyandera request), risiko konsistensinya rendah (kirim ulang aman
dengan idempotency key), dan biayanya kecil untuk tim 4. Pencarian ditangani
dulu di dalam monolith (indeks, cache jadwal, pagination) karena DB 45% belum
jenuh; pembayaran tetap satu transaksi dengan kunci slot. Risiko: antrean
notifikasi bisa menumpuk dan pesan terlambat; dimitigasi retry + dead-letter
dan metrik umur antrean.

## Langkah pertama terkecil yang reversibel

Di balik feature flag: tulis notifikasi ke tabel outbox dalam transaksi yang
sama, worker terpisah mengirim ke WA dengan retry; flag mati = kembali sinkron
tanpa migrasi data. Pantau 2 minggu: p95 latensi request pembayaran, sukses
kirim WA, umur antrean tertua, error rate. Lanjut bila p95 turun >=30% dan
sukses kirim >=99% dengan umur antrean p95 < 60 detik; rollback bila sukses
kirim <97%, umur antrean >10 menit, atau insiden naik di atas 1/bulan.

## Bukti yang mengubah keputusan

Bila setelah cache CPU pencarian tetap >85% pada Sabtu atau DB melewati 75%
berkelanjutan, ekstrak pencarian berikutnya; bila timeout WA ternyata <1%
request, pembatalan ekstrak notifikasi lebih murah daripada merawat antrean.
