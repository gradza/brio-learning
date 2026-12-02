# L48 Review 3 — E2E happy path (1 skenario, dijalankan dengan curl).
# Skenario: pengguna mendaftar dengan data valid (email baru + password 8+ karakter)
# sampai melihat pesan 'cek email konfirmasi'.
#
# Perintah:
#   curl -s -X POST http://localhost:3005/daftar \
#     -H 'Content-Type: application/json' \
#     -d '{"email":"[EMAIL-REDACTED]","password":"kata-sandi-aman"}'
#
# Respons yang diharapkan (200):
#   {"email":"[EMAIL-REDACTED]","pesan":"Pendaftaran berhasil, cek email konfirmasi"}
# Hasil curl tercatat di r3_e2e.log.
# Refleksi: kasus yang SENGAJA tidak diuji lewat E2E — semua kasus gagal
# (email tidak valid, password pendek, email duplikat, DB gagal, email gagal
# terkirim). Alasannya: kasus-kasus itu sudah tertutup unit + integration test
# yang berjalan dalam milidetik dan gagalnya mudah dilacak; mengulanginya lewat
# E2E hanya menambah waktu dan kerapuhan tanpa menambah keyakinan — E2E
# disisakan untuk 1 alur kritis pengguna (jalur bahagia pendaftaran).
