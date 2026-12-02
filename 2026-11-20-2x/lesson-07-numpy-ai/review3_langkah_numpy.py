"""L7 Putaran 3 — Analisis Langkah Harian 3 Orang dengan NumPy.

Review ID: 10 | Putaran: 3 dari 3 | Tanggal: 2026-11-20
Data: jumlah langkah 3 orang x 7 hari (4.000-15.000), berbeda dari putaran 2 (suhu).
"""
import numpy as np

# Array 2D 3x7: langkah harian 3 orang selama 7 hari
langkah = np.array([
    [8200, 10400, 9800, 12300, 7600, 14100, 6900],    # Andi
    [11200, 9300, 10500, 8800, 12900, 7400, 11800],   # Budi
    [6500, 7100, 8900, 10200, 9600, 13300, 14800],    # Citra
], dtype=float)
nama = ["Andi", "Budi", "Citra"]
print("Array langkah (3x7):\n", langkah)
print("shape awal:", langkah.shape)

# 1) Total & rata-rata tiap orang (axis=1); rata-rata semua orang tiap hari (axis=0)
total_orang = langkah.sum(axis=1)
rata_orang = langkah.mean(axis=1)
rata_hari = langkah.mean(axis=0)
print("\nTotal langkah tiap orang (axis=1):", dict(zip(nama, total_orang.astype(int))))
print("Rata-rata langkah tiap orang (axis=1):", dict(zip(nama, np.round(rata_orang, 1))))
print("Rata-rata langkah semua orang tiap hari (axis=0):", np.round(rata_hari, 1))

# 2) Boolean indexing: hari dengan langkah >= 10.000
target = langkah[langkah >= 10000]
print("\nHari mencapai target >= 10.000 langkah:", target.astype(int))
print("Jumlah hari target tercapai:", target.size, "dari", langkah.size, "hari")

# 3) Broadcasting: ubah langkah menjadi kilometer (1 km ~ 1.300 langkah), bulatkan
km = np.round(langkah / 1300, 2)
print("\nJarak tempuh (km) — broadcasting langkah/1300, dibulatkan:\n", km)
print("Total km tiap orang:", dict(zip(nama, np.round(km.sum(axis=1), 2))))

# 4) Reshape 3x7 -> 7x3
langkah_7x3 = langkah.reshape(7, 3)
print("\nshape sebelum reshape:", langkah.shape, "-> sesudah reshape(7,3):", langkah_7x3.shape)
print("Array 7x3 (baris=hari, kolom=orang):\n", langkah_7x3)
print("Yang berubah: bentuk (shape) dan arti baris/kolom — sekarang tiap baris adalah satu hari")
print("dengan 3 kolom orang; yang tetap: jumlah elemen (21), urutan nilai, dan total keseluruhan:",
      int(langkah.sum()), "==", int(langkah_7x3.sum()))

# Verifikasi otomatis
assert langkah.shape == (3, 7)
assert total_orang.shape == (3,) and rata_hari.shape == (7,)
assert target.size == int((langkah >= 10000).sum())
assert langkah_7x3.shape == (7, 3)
assert np.allclose(km, np.round(langkah / 1300, 2))
assert langkah.sum() == langkah_7x3.sum()
print("\nSemua assert lolos.")

print("""
PERBANDINGAN DENGAN NESTED LIST + LOOP PYTHON BIASA:
- Dengan list bersarang, total/rata-rata tiap orang butuh loop luar per orang dan
  loop dalam per hari (atau sum() per baris), dan rata-rata per hari butuh loop
  kolom demi kolom dengan indeks manual — mudah salah indeks dan panjang.
- Boolean indexing (>= 10.000) pada list butuh dua loop bersarang + if + append;
  pada NumPy cukup satu ekspresi dan hasilnya langsung array.
- Broadcasting (bagi 1.300 untuk semua elemen) pada list butuh list comprehension
  bersarang; pada NumPy satu operasi yang dieksekusi di C sehingga jauh lebih
  cepat, apalagi bila datanya ribuan baris seperti data kesehatan/AI sungguhan.
- Reshape pada list berarti membangun ulang struktur baris/kolom secara manual;
  pada NumPy cukup .reshape(7, 3) tanpa menyalin data.
""")
