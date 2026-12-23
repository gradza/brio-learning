"""487 NumPy: nilai 5 siswa x 4 mapel + broadcasting."""
import numpy as np
print("numpy", np.__version__)
# baris=siswa, kolom=mapel [Matematika, Bahasa, IPA, IPS]
nilai = np.array([[80, 90, 70, 60],
                  [65, 75, 85, 95],
                  [90, 88, 92, 84],
                  [55, 60, 58, 62],
                  [78, 82, 76, 88]], dtype=float)
assert nilai.shape == (5, 4)
rata_siswa = nilai.mean(axis=1)
tertinggi_mapel = nilai.max(axis=0)
rata_mapel = nilai.mean(axis=0)
di_bawah_70 = rata_siswa < 70
assert np.allclose(rata_siswa, [75.0, 80.0, 88.5, 58.75, 81.0])
assert list(tertinggi_mapel) == [90.0, 90.0, 92.0, 95.0]
assert list(np.where(di_bawah_70)[0]) == [3]  # hanya siswa ke-4 (indeks 3)
print("rata-rata tiap siswa:", rata_siswa)
print("tertinggi tiap mapel:", tertinggi_mapel, "| rata-rata mapel:", rata_mapel)
print("siswa rata-rata<70 (indeks):", list(np.where(di_bawah_70)[0]))
# broadcasting (3,1) + (4,) -> (3,4)
a = np.array([[1], [2], [3]]); b = np.array([10, 20, 30, 40])
c = a + b
assert a.shape == (3, 1) and b.shape == (4,) and c.shape == (3, 4)
assert c.tolist() == [[11,21,31,41],[12,22,32,42],[13,23,33,43]]
print("broadcasting (3,1)+(4,)->(3,4):\n", c)
print("OK 487 NumPy rata-rata/tertinggi/tanda<70 + broadcasting terbukti")
