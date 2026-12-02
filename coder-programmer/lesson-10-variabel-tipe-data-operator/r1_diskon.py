"""Pelajaran 10, Putaran 1: kalkulator diskon toko.
Meminta nama pembeli dan harga barang, menghitung diskon 20% jika harga
di atas Rp100.000, lalu mencetak nama, harga awal, diskon, dan total bayar.
Menggunakan operator perbandingan (>) dan operator logika (and).
"""

nama_pembeli = input("Nama pembeli: ")
harga_awal = float(input("Harga barang (Rp): "))

# Syarat diskon: harga harus di atas 100000 DAN lebih besar dari nol.
layak_diskon = harga_awal > 100000 and harga_awal > 0
diskon = harga_awal * 20 / 100 if layak_diskon else 0
total_bayar = harga_awal - diskon

print("Nama pembeli:", nama_pembeli)
print("Harga awal: Rp", int(harga_awal))
print("Diskon: Rp", int(diskon))
print("Total bayar: Rp", int(total_bayar))
