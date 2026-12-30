# Review 507 Ronde 3 — SRE Dasar (OTP)

ReviewId: 380. Angka dihitung/di-assert `main.py`.

## 1. Tabel kuantitatif
| Besaran | Rumus | Hasil |
|---|---|---|
| SLI saat ini | 1 - 2.400/1.200.000 | 99,8% (SLO 99,9%, belum tercapai) |
| Budget 30 hari | 0,1% x 3.000.000 | 3.000 kejadian buruk |
| Terpakai / sisa | 2.400 / 3.000-2.400 | 80% / 600 |
| Burn vs ideal | 80% budget pada 40% waktu | 2,0x |
| Laju buruk | 2.400/12 hari | 200/hari → sisa habis ±3 hari |
| Burn saat gangguan | 0,8% / 0,1% | 8x |

## 2. Keputusan dan mitigasi berurutan
Rilis login sosial DITUNDA: sisa budget hanya 600 dan burn gangguan 8x;
mengubah alur autentikasi di tengah insiden parsial menambah variabel.
Urutan mitigasi: (1) batasi retry dengan exponential backoff + jitter dan
batas percobaan (menghentikan beban antrean buatan sendiri); (2) failover
trafik operator terdampak ke penyedia cadangan; (3) antrean prioritas untuk
OTP login dibanding pesan non-kritis; (4) feature flag siap mematikan jalur
baru bila dipakai. Eskalasi bila burn 1 jam tetap > 4x setelah failover atau
error operator lain ikut naik. Rollback/failover dibalik bila penyedia
cadangan error > penyedia utama selama 15 menit. Insiden selesai bila SLI
per operator kembali >= 99,9% selama 2 jam dan burn 6 jam < 1x — bukan
karena CPU terlihat normal.

## 3. Peran, timeline 30 menit, update eksternal
IC menetapkan severitas dan freeze rilis (0-5 mnt); Operations Lead memasang
backoff lalu failover (5-20 mnt); Communications Lead menerbitkan update
(10 mnt) dan berikutnya tiap 30 mnt; Scribe mencatat keputusan dan angka
SLI per operator (sepanjang insiden).
Update eksternal: "Sebagian pengguna operator tertentu mengalami keterlambatan
atau kegagalan menerima OTP login. Kami mengalihkan pengiriman ke penyedia
cadangan dan membatasi pengiriman ulang otomatis. Update berikutnya dalam
30 menit." (Tanpa janji waktu pulih.)

## 4. Postmortem blameless
Faktor sistemik: ketergantungan satu penyedia per operator, retry tanpa jeda
yang memperparah antrean, pemantauan hanya agregat global sehingga segmen
operator 4% gagal terlambat terlihat. Action item SMART: (a) SLI+alert per
operator, owner SRE, 14 hari, verifikasi alert uji per segmen; (b) backoff+
jitter+batas retry sebagai standar klien OTP, owner tim platform, 21 hari,
verifikasi beban antrean saat uji gangguan; (c) failover otomatis teruji,
owner Operations Lead, 30 hari, verifikasi latihan failover dengan burn
tetap < 1x.

## Kuis
Jawaban saya: opsi ke-3 — celah pengukuran: pecah SLI per region/segmen,
tetapkan ambang dan alert segmen, investigasi meski agregat hijau. Alasan:
SLO global menyembunyikan penderitaan 8% pengguna; mengeluarkan region dari
SLI atau menaikkan target global tidak memperbaiki pengukuran segmen.
