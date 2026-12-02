# L48 — Skenario end-to-end manual (puncak piramida: sedikit, menyerupai pengguna)
# Fitur: hitung total belanja. Dijalankan manual terhadap r1_server.js di port 3000.
#
# Langkah pengguna:
# 1. Buka terminal, jalankan `node r1_server.js` (server mendengarkan port 3000).
# 2. Kirim keranjang: POST /total dengan body
#    {"items":[{"harga":50000,"jumlah":2},{"harga":10000,"jumlah":1}]}
#    (curl: curl -s -X POST localhost:3000/total -H 'Content-Type: application/json'
#     -d '{"items":[{"harga":50000,"jumlah":2},{"harga":10000,"jumlah":1}]}')
# 3. Harapan: respons 200 dengan {"total":110000}.
# 4. Kirim keranjang kosong {"items":[]} -> harapan {"total":0}.
# 5. Kirim body salah {"items":"bukan-array"} -> harapan 400 + pesan error.
# 6. Matikan server (Ctrl+C).
#
# Hasil aktual (dijalankan saat penulisan skenario, lihat r1_e2e.log):
# - Langkah 2: 200 {"total":110000} OK
# - Langkah 4: 200 {"total":0} OK
# - Langkah 5: 400 {"pesan":"items harus array"} OK
# Kesimpulan: alur lengkap pengguna (buka server -> kirim keranjang -> lihat total
# yang benar -> tangani input salah) bekerja end-to-end.
