# Runbook: Alert Error Rate (burn rate ≥ 2x selama 1 jam)

SLI: request sukses (non-5xx, < 500 ms). SLO: 99,9% / 30 hari.
Error budget: 43,2 menit downtime atau 30.000 request gagal per 30 hari
(pada 1 juta request/hari — lihat `main.py`).

1. **Konfirmasi & ukur (5 menit):** buka dashboard SLI; pastikan bukan
   gangguan pemantauan. Catat error rate kini, burn rate, dan sisa budget.
   Bila sisa budget < 25%, eskalasi ke pemilik layanan segera.
2. **Batasi dampak:** cek deploy/config change terakhir; bila korelasi
   jelas, rollback dulu, investigasi kemudian. Aktifkan feature flag
   kill-switch untuk jalur yang error bila ada.
3. **Klasifikasi:** pisahkan error per endpoint, versi, dan dependensi
   (DB, layanan hilir, pihak ketiga). Tentukan apakah sumbernya kode,
   kapasitas, atau dependensi eksternal.
4. **Mitigasi:** sesuai kelasnya — rollback, tambah replika/naikkan limit,
   circuit-breaker ke dependensi yang sakit, atau mode degradasi
   (sajikan cache). Verifikasi error rate turun di bawah burn 1x.
5. **Tutup & tindak lanjut:** umumkan pulih di kanal insiden dengan angka
   budget yang terbakar; buka tiket postmortem (penyebab, deteksi, aksi
   pencegahan) dalam 2 hari kerja; bekukan rilis non-kritis bila budget
   tersisa < 10% sampai jendela SLO bergulir.
