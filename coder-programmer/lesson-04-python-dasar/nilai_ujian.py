# Pelajaran 4 — Python Dasar: Variabel, Tipe Data, dan Kontrol Alur
# Meminta nama dan nilai ujian, lalu menampilkan pesan kelulusan.

nama = input("Masukkan nama: ")
nilai = int(input("Masukkan nilai ujian (0-100): "))

print(f"Nama: {nama} ({type(nama).__name__}), Nilai: {nilai} ({type(nilai).__name__})")

if nilai >= 80:
    print("Lulus dengan baik")
elif nilai >= 60:
    print("Lulus")
else:
    print("Belum lulus")
