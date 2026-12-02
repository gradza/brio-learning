# V2 Pelajaran 7 — NumPy untuk AI (lebih sulit dari Ronde 1)
# Ronde 1: mean/max/min + matriks x10. Ronde 2: statistik lengkap, perkalian
# matriks, broadcasting, dan benchmark NumPy vs list Python.
import timeit

import numpy as np

nilai = np.array([85, 90, 78, 92, 88])
print("Nilai:", nilai)
print("mean:", nilai.mean(), "| median:", np.median(nilai),
      "| std:", round(float(nilai.std()), 4),
      "| min:", nilai.min(), "| max:", nilai.max(),
      "| persentil 25/75:", np.percentile(nilai, [25, 75]))
assert abs(nilai.mean() - 86.6) < 1e-9
assert np.median(nilai) == 88
assert nilai.max() == 92 and nilai.min() == 78

# Matriks: perkalian matriks (bukan sekadar x10) + transpose + determinan
A = np.array([[1, 2, 3], [4, 5, 6]])
B = np.array([[7, 8], [9, 10], [11, 12]])
C = A @ B
print("\nA (2x3) @ B (3x2) =\n", C)
assert C.shape == (2, 2)
assert C.tolist() == [[58, 64], [139, 154]]
print("A x 10 =\n", A * 10)
print("A transpose shape:", A.T.shape)
M = np.array([[1, 2], [3, 4]])
print("det([[1,2],[3,4]]) =", round(float(np.linalg.det(M)), 4))
assert abs(np.linalg.det(M) - (-2.0)) < 1e-9

# Broadcasting: tambah vektor ke tiap baris matriks
print("A + [10,20,30] (broadcasting) =\n", A + np.array([10, 20, 30]))

# Benchmark: NumPy vs list Python untuk 1 juta elemen
besar = np.arange(1_000_000)
besar_list = list(range(1_000_000))
t_numpy = timeit.timeit(lambda: besar * 2, number=10)
t_list = timeit.timeit(lambda: [x * 2 for x in besar_list], number=10)
print(f"\nBenchmark 1 juta elemen x10 run: NumPy {t_numpy:.4f}s vs list {t_list:.4f}s "
      f"-> NumPy {t_list / t_numpy:.1f}x lebih cepat")
assert t_numpy < t_list, "NumPy seharusnya lebih cepat dari list comprehension di sini"
assert (besar * 2)[0] == 0 and (besar * 2)[-1] == 1_999_998

print("\nSemua pemeriksaan NumPy V2 lulus.")
