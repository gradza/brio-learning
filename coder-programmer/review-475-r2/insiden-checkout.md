# Insiden checkout

Severity: SEV-2

- 19.10 alert error rate 4% + p95 2,5d terkonfirmasi (10 mnt setelah rilis)
- 19.12 incident commander ditunjuk; bekukan rilis lain; cek dashboard per versi
- 19.15 bandingkan error versi baru vs lama; CPU DB normal -> bukan saturasi DB
- 19.18 bukti: error terkonsentrasi di versi baru -> keputusan ROLLBACK
- 19.20 rollback dimulai; status update pertama terkirim
- 19.25 verifikasi error rate turun ke ~0,1% dan p95 < 400ms; pantau 30 mnt

Budget: 30,000 gagal/30 hari; habis ~18 jam pada error 4%.

Status 1: Sebagian pengguna mengalami kegagalan checkout sejak 19.10 WIB. Tim sedang menangani; penyebab pasti belum terkonfirmasi. Pembaruan berikutnya 19.30.

Status 2: Mitigasi selesai: layanan dikembalikan ke versi sebelumnya dan tingkat kegagalan checkout kembali normal. Pemantauan berlanjut; laporan menyusul.
