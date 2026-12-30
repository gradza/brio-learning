# Review 507 Ronde 2 — SRE Dasar (Audit Error Budget)

ReviewId: 372. Angka dihitung `main.py` dan di-assert.

## 1. Hitungan
- SLI 30 hari = 1 - 18.000/4.000.000 = 99,55% < SLO 99,6% → SLO tidak tercapai.
- Budget buruk maksimum = 0,4% x 4.000.000 = 16.000 kejadian.
- Terpakai 18.000/16.000 = 112,5%; sisa = -2.000 (sudah lewat).
- Burn rate 24 jam = (2.000/200.000) / 0,4% = 1,0%/0,4% = 2,5x. Pada laju ini
  budget sebulan habis dalam ±12 hari.

## 2. Keputusan rilis Jumat 16.30: TUNDA
Rilis fitur rekomendasi + migrasi basis data ditunda. Alasan berbasis angka:
budget sudah negatif dan burn 2,5x menunjukkan degradasi sedang berlangsung,
bukan sekadar riwayat; migrasi DB sulit di-rollback dan Jumat sore memperkecil
jendela respons. Kriteria menghentikan/rollback bila rilis terbatas tetap
dipaksakan untuk perbaikan: burn 1 jam > 4x atau SLI 1 jam < 99,0% atau error
migrasi > 0 → matikan feature flag/rollback. Syarat melanjutkan lagi: burn
24 jam < 1x selama 2 hari berturut-turut, penyebab 2.000 kejadian buruk 24 jam
teridentifikasi dan dimitigasi, dan rencana migrasi punya jalur rollback
teruji di staging.

## 3. Peran 60 menit pertama bila burn berlanjut
| Peran | Tanggung jawab utama | Wewenang keputusan | Pemicu eskalasi |
|---|---|---|---|
| Incident Commander | Menetapkan severitas, ritme update, prioritas | Deklarasi insiden & freeze rilis | Burn 1 jam > 4x |
| Operations Lead | Mitigasi teknis (rollback, scaling, matikan flag) | Rollback tanpa menunggu produk | Mitigasi pertama gagal 30 menit |
| Communications Lead | Status page & pesan pengguna berkala | Bunyi pengumuman eksternal | Dampak meluas ke layanan lain |
| Scribe | Timeline, keputusan, angka SLI/burn | Meminta klarifikasi keputusan tak tercatat | Keputusan tanpa pemilik/waktu |

## 4. Action item blameless
- Deteksi (pemilik: SRE on-call, tenggat 7 hari): alert burn-rate multi-jendela
  1 jam/6 jam terpasang; bukti: alert uji firing tercatat dan diterima on-call.
- Mitigasi (pemilik: Operations Lead, tenggat 14 hari): feature flag + rollback
  migrasi teruji di staging; bukti: latihan rollback < 15 menit terdokumentasi.
- Pencegahan (pemilik: tim platform, tenggat 30 hari): gerbang CI menolak rilis
  berisiko saat sisa budget <= 0 tanpa persetujuan IC; bukti: pipeline uji
  terblokir pada skenario budget habis.

## Kuis
Jawaban saya: opsi ke-2 — tunda perubahan berisiko tak mendesak, prioritaskan
keandalan, sepakati kriteria terukur untuk melanjutkan. Alasan: budget 95%
terpakai berarti sisa ruang gagal hampir nol; menurunkan SLO sepihak atau
mengeluarkan insiden dari SLI hanya memalsukan angka, bukan keandalan.
