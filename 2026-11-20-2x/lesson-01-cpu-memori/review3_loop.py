# L1 Putaran 3 (server) — CPU manusia: loop penjumlahan
# Kuis baru: a=10, b=a+5 (=15), a=20, print(b) -> 15 (indeks 0).
# b menyalin NILAI a saat itu (15); perubahan a sesudahnya tidak memengaruhi b.

# Prediksi sebelum menjalankan: total = 4+7+2 = 13.
total = 0
for angka in [4, 7, 2]:
    total = total + angka
print(f"total [4,7,2] = {total}")
assert total == 13

# Trace table (fetch-decode-execute per iterasi):
# Langkah | Instruksi CPU | total & angka di RAM | Yang dilakukan CPU
# 1 | total = 0 | total=0 | ambil instruksi, simpan 0 ke RAM (total)
# 2 | angka=4; total=0+4 | total=4, angka=4 | ambil 4 dari list, baca total dari RAM, hitung 0+4, simpan 4 (total lama 0 ditimpa)
# 3 | angka=7; total=4+7 | total=11, angka=7 | hitung 4+7, simpan 11 (total lama 4 ditimpa)
# 4 | angka=2; total=11+2 | total=13, angka=2 | hitung 11+2, simpan 13
# 5 | print(total) | total=13 | baca total dari RAM, cetak 13
# CPU mengulang siklus ambil-terjemahkan-jalankan pada SETIAP iterasi karena
# setiap iterasi adalah instruksi baru (dengan data baru) yang harus diambil dari memori.

# Variasi: tambah 10 ke daftar, lalu total = total * 2 sebelum print
# Prediksi: (4+7+2+10) = 23, lalu 23*2 = 46.
total = 0
for angka in [4, 7, 2, 10]:
    total = total + angka
total = total * 2
print(f"total [4,7,2,10] * 2 = {total}")
assert total == 46

# Kuis
a = 10
b = a + 5
a = 20
print(f"Kuis: a=10, b=a+5={b}, a diubah jadi {a}, print(b) = {b}")
assert b == 15

# Refleksi: jika listrik mati di tengah pengulangan kedua, total dan angka yang
# tersimpan di RAM hilang — RAM hanya menyimpan data sementara selama ada listrik.
# Setelah komputer dinyalakan lagi, RAM kosong, jadi data itu tidak bisa dipulihkan
# dari RAM; hanya data yang sempat disimpan ke disk/SSD yang bisa dibaca kembali.
print("REFLEKSI: RAM hilang saat listrik mati — data tengah jalan tidak bisa dipulihkan dari RAM.")
