# Pelajaran 7 — Python untuk AI: NumPy, Array, dan Ekosistem Data Science
import numpy as np

# Nilai ujian lima teman
nilai = np.array([85, 90, 78, 92, 88])
print("Nilai:", nilai)
print("Rata-rata:", nilai.mean())
print("Nilai tertinggi:", nilai.max())
print("Nilai terendah:", nilai.min())
print("Jumlah:", nilai.sum())
print("Bentuk array nilai:", nilai.shape, "| dtype:", nilai.dtype)

# Array dua dimensi 2x3
matriks = np.array([[1, 2, 3], [4, 5, 6]])
print("\nMatriks 2x3:\n", matriks)
print("Shape:", matriks.shape)
print("Matriks x 10:\n", matriks * 10)

# Perbandingan dengan list Python biasa
nilai_list = [85, 90, 78, 92, 88]
print("\nList Python biasa:", nilai_list)
print("List * 2 (menggandakan isi, BUKAN mengalikan tiap elemen):", nilai_list * 2)
print("NumPy array * 2 (mengalikan tiap elemen):", nilai * 2)
print("Rata-rata list harus dihitung manual: sum/len =", sum(nilai_list) / len(nilai_list))
print("Rata-rata NumPy langsung: nilai.mean() =", nilai.mean())
