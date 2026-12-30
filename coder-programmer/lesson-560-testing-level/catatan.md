# 560 Testing Unit/Integrasi/E2E

## Konsep (kata sendiri)
Unit: kecil, cepat, terisolasi, mock jaringan. Integrasi: komponen+DB sungguhan menangkap kontrak. E2E: alur pengguna utuh, keyakinan tertinggi tapi lambat/rapuh — sedikit, alur kritis. Piramida: banyak unit, lebih sedikit integrasi, sangat sedikit E2E.

## Refleksi
Tiap level menangkap kelas bug berbeda; mengganti semua dengan E2E membuat suite lambat dan rapuh.

## Kuis
Karakteristik E2E vs unit? Lebih lambat tetapi menguji alur pengguna secara utuh (opsi indeks 1).

## Catatan jujur
E2E disimulasikan sebagai skenario langkah di Python, bukan browser sungguhan; hash sha256 hanya contoh uji (produksi bcrypt/Argon2). Tanpa commit GitHub.
