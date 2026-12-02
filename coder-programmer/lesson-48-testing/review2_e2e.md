# L48 Review 2 — E2E happy path (1 skenario, dijalankan dengan curl).
# Skenario: pengguna memasukkan berat 3 kg dan alamat tujuan (jarak 25 km),
# memilih layanan reguler, lalu melihat ongkir yang benar.
#
# Perintah:
#   curl -s -X POST http://localhost:3003/ongkir \
#     -H 'Content-Type: application/json' \
#     -d '{"berat":3,"jarak":25,"layanan":"reguler"}'
#
# Perhitungan manual: 10000 + 2000*3 + 500*25 = 10000 + 6000 + 12500 = Rp28.500.
# Hasil curl tercatat di r2_e2e.log (dijalankan saat server review2_server.js aktif).
# Status: LOLOS — respons 200, ongkir Rp28.500 sesuai hitungan manual.
