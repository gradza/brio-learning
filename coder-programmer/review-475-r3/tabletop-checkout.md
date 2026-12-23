# Tabletop insiden checkout

Budget = 2.000.000 x 0,1% = 2000; sisa 300; habis ~10 menit pada 30 gagal/menit.

- Severity SEV-2: 5% checkout gagal = dampak pengguna nyata; sisa budget 300 (15%)
- Hipotesis utama: rilis versi baru (error mulai 5 mnt setelah deploy, hanya endpoint baru)
- Cek cepat 1: bandingkan error rate versi baru vs lama per endpoint
- Cek cepat 2: log/trace error checkout versi baru + status feature flag
- Keputusan: rollback / matikan feature flag / alihkan trafik ke versi lama SEKARANG,
- tanpa menunggu akar penyebab sempurna; pemicu: error terkonsentrasi di versi baru
- Kriteria pulih: error rate < 0,1% dan p95 normal selama 30 menit pengamatan

Status stakeholder: Sebagian pelanggan mengalami kegagalan saat checkout sejak beberapa menit setelah pembaruan layanan pagi ini. Kami sedang mengembalikan layanan ke versi sebelumnya untuk menghentikan dampaknya. Penyebab pasti masih kami selidiki dan belum dapat kami pastikan. Pembaruan berikutnya dalam 15 menit.

Tanpa menurunkan SLO, mematikan alert, atau menyalahkan pen-deploy.
