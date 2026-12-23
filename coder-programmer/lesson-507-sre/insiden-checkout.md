# Insiden Checkout Lambat 507

SLI: proporsi checkout berhasil dalam <1 detik = 97.00% (jendela simulasi).
SLO: 99,5% per 30 hari. Error budget 500 dari 100,000 request;
aktual gagal+lambat 3,000, budget terlampaui.

Mitigasi: (1) rollback rilis terakhir yang berkorelasi dengan lonjakan p95;
(2) naikkan replika checkout + batasi retry klien agar tidak memperparah;
(3) aktifkan mode degradasi: matikan rekomendasi non-kritis di checkout.

Pesan status: "Sebagian pengguna mengalami checkout lambat/gagal sejak
pukul ini. Tim sedang menangani dan akan memperbarui status dalam 30 menit.
Data pembayaran yang sudah terkonfirmasi tetap aman."

Postmortem tanpa menyalahkan:
- Garis waktu, dampak pengguna, deteksi (alert % checkout gagal vs SLO).
- Faktor penyebab sistemik: tidak ada load test jalur checkout baru,
  retry tanpa backoff memperparah antrean.
- Tindakan perbaikan 1: alert burn-rate SLO + dashboard per versi rilis.
- Tindakan perbaikan 2: uji beban checkout di CI dan batas retry+backoff.
