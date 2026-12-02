"""L7 Putaran 2 — Analisis Suhu Harian 3 Minggu dengan NumPy.

Review ID: 9 | Putaran: 2 dari 3 | Tanggal: 2026-11-20
Data: suhu harian (derajat C) 3 minggu x 7 hari, angka berbeda dari putaran 1.
"""
import numpy as np

# 1) Array 2D 3x7: suhu harian selama 3 minggu (angka buatan, 24-35 C)
suhu = np.array([
    [29, 31, 33, 28, 30, 34, 27],   # minggu 1
    [32, 30, 35, 31, 29, 33, 30],   # minggu 2
    [28, 26, 31, 34, 32, 29, 25],   # minggu 3
], dtype=float)
print("Array suhu (3x7):\n", suhu)
print("shape awal:", suhu.shape)

# 1) Rata-rata tiap minggu (axis=1), rata-rata hari yang sama (axis=0), std keseluruhan
rata_mingguan = suhu.mean(axis=1)
rata_hari_sama = suhu.mean(axis=0)
std_semua = suhu.std()
print("\nRata-rata tiap minggu (axis=1):", rata_mingguan)
print("Rata-rata hari yang sama di 3 minggu (axis=0):", rata_hari_sama)
print("Simpangan baku seluruh data:", round(float(std_semua), 4))

# 2) Boolean indexing: hari bersuhu > 32 C
panas = suhu[suhu > 32]
print("\nHari bersuhu > 32 C:", panas)
print("Jumlah hari panas:", panas.size)

# 3) Broadcasting: selisih tiap suhu terhadap rata-rata keseluruhan
rata_total = suhu.mean()
selisih = suhu - rata_total
print("\nRata-rata keseluruhan:", round(float(rata_total), 4))
print("Selisih tiap suhu terhadap rata-rata (broadcasting):\n", np.round(selisih, 2))
print("Cek: rata-rata array selisih ~ 0:", round(float(selisih.mean()), 10))

# 4) Ubah bentuk 3x7 -> 7x3, lalu slicing minggu ke-2
suhu_t = suhu.T
print("\nshape sebelum transpose:", suhu.shape, "-> sesudah .T:", suhu_t.shape)
print("Array 7x3 (transpos):\n", suhu_t)
minggu2 = suhu[1, :]
print("Data minggu ke-2 (slicing suhu[1, :]):", minggu2)

# Verifikasi otomatis
assert suhu.shape == (3, 7)
assert rata_mingguan.shape == (3,)
assert rata_hari_sama.shape == (7,)
assert suhu_t.shape == (7, 3)
assert minggu2.shape == (7,)
assert panas.size == int((suhu > 32).sum())
assert np.allclose(selisih.mean(), 0)
print("\nSemua assert lolos: shape, axis, boolean indexing, dan broadcasting benar.")

# 5) Kesimpulan
print("""
KESIMPULAN:
- Operasi axis (mean(axis=0/1)) menggantikan loop bersarang: satu baris kode
  menghitung rata-rata 3 minggu sekaligus, tanpa perulangan manual per baris/kolom.
- Boolean indexing (suhu[suhu > 32]) memfilter 21 elemen dalam satu ekspresi;
  dengan list biasa butuh loop + if + append, dan hasilnya tetap list biasa.
- Broadcasting (suhu - rata_total) menerapkan satu skalar ke seluruh array 3x7
  sekaligus di level C (vectorized), sehingga jauh lebih cepat daripada loop
  Python yang memproses elemen satu per satu, apalagi saat data membesar
  (ribuan baris) seperti pada dataset AI/data science sungguhan.
""")
