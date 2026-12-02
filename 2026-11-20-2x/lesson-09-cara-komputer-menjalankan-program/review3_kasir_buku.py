# L9 Putaran 3 (server) — Kasir toko buku sebagai CPU (8 baris program)
# Kuis baru: total = harga * jumlah di baris 3 sebelum harga disimpan di baris 2
# -> program gagal/error karena nilai harga belum diambil/disimpan di memori (indeks 2).
harga_buku = 30000
jumlah = 3
total = harga_buku * jumlah
if total >= 75000:
    total = total - 10000
print(total)
print("Terima kasih")
bayar = 100000
kembalian = bayar - total
print(kembalian)

# Tabel pelacakan (Baris | Instruksi yang diambil CPU | Apa yang berubah di memori | Nilai variabel):
# 1 | harga_buku = 30000 | SIMPAN 30000 ke harga_buku | harga_buku=30000
# 2 | jumlah = 3 | SIMPAN 3 ke jumlah | jumlah=3
# 3 | total = harga_buku * jumlah | HITUNG 30000*3, SIMPAN ke total | total=90000
# 4 | if total >= 75000 | BANDINGKAN 90000 >= 75000 (True) | total=90000
# 5 | total = total - 10000 | HITUNG 90000-10000, SIMPAN ke total | total=80000
# 6 | print(total) | BACA total dari memori, CETAK | total=80000 (dicetak 80000)
# 7 | print("Terima kasih") | CETAK teks | tidak ada perubahan variabel
# 8 | bayar = 100000 | SIMPAN 100000 ke bayar | bayar=100000
# 9 | kembalian = bayar - total | HITUNG 100000-80000, SIMPAN ke kembalian | kembalian=20000
# 10 | print(kembalian) | BACA kembalian, CETAK | kembalian=20000 (dicetak 20000)
# Total berubah 90000 -> 80000 setelah diskon. Kembalian = 20000.
# Jika baris hitung total dijalankan SEBELUM harga_buku dan jumlah disimpan,
# CPU tidak punya nilai untuk dikalikan — komputer tidak bisa 'menebak' nilainya,
# jadi program gagal/error (NameError di Python).
