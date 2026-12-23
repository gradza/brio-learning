# 439 - NumPy: skor nasabah dengan z-score (review ronde 2)
# Kolom X: [penghasilan, utang, kolom3, kolom4] (satuan sesuai soal).
# std memakai ddof=0 (populasi, bawaan numpy) agar z-score ber-std tepat 1.
import numpy as np

X = np.array([[12, 30, 34, 8], [7, 45, 28, 3], [20, 25, 45, 18], [5, 10, 24, 2],
              [15, 80, 39, 12], [9, 18, 31, 6], [25, 40, 50, 22], [6, 55, 27, 4]],
             dtype=float)
assert X.shape == (8, 4)

mean = X.mean(axis=0)
std = X.std(axis=0)
Z = (X - mean) / std                       # broadcasting per kolom
print("mean per kolom:", np.round(mean, 4))
print("std  per kolom:", np.round(std, 4))
print("mean Z:", np.round(Z.mean(axis=0), 10), " std Z:", np.round(Z.std(axis=0), 10))
assert np.allclose(mean, [12.375, 37.875, 34.75, 9.375])
assert np.allclose(std, [6.7070, 20.9847, 8.5987, 6.8727], atol=1e-4)
assert np.allclose(Z.mean(axis=0), 0, atol=1e-12)   # mean z-score ~ 0
assert np.allclose(Z.std(axis=0), 1, atol=1e-12)    # std z-score ~ 1

w = np.array([0.45, -0.35, 0.05, 0.15])
skor = Z @ w
urutan_turun = np.argsort(-skor) + 1        # nomor nasabah 1-based, skor tertinggi dulu
print("\nskor per nasabah:", np.round(skor, 4))
print("urutan argsort menurun (1-based):", urutan_turun.tolist())
assert np.allclose(skor, [0.0718, -0.6579, 0.9742, -0.2534,
                          -0.4445, 0.0096, 1.1758, -0.8757], atol=1e-4)
assert urutan_turun.tolist() == [7, 3, 1, 6, 4, 5, 2, 8]
assert np.argsort(skor).tolist() == [7, 1, 4, 3, 5, 0, 2, 6]  # argsort menaik (0-based)

# Mask risiko: skor < 0 DAN utang/(penghasilan*12) > 0.3
rasio_utang = X[:, 1] / (X[:, 0] * 12)
mask_risiko = (skor < 0) & (rasio_utang > 0.3)
nasabah_risiko = (np.where(mask_risiko)[0] + 1).tolist()
print("rasio utang:", np.round(rasio_utang, 4))
print("nasabah risiko (1-based):", nasabah_risiko)
assert nasabah_risiko == [2, 5, 8]

# What-if: penghasilan x1.1, utang x0.8; skor dihitung dengan mean/std AWAL.
X_baru = X * np.array([1.1, 0.8, 1.0, 1.0])
skor_baru = ((X_baru - mean) / std) @ w
kenaikan = skor_baru - skor
terbesar = int(np.argmax(kenaikan)) + 1
pindah = (np.where((skor <= 0) & (skor_baru > 0))[0] + 1).tolist()
print("\nskor what-if:", np.round(skor_baru, 4))
print("kenaikan skor:", np.round(kenaikan, 4))
print(f"kenaikan terbesar: nasabah {terbesar} (+{kenaikan.max():.4f})")
print(f"pindah dari <=0 ke >0: {pindah} (jumlah {len(pindah)})")
assert np.allclose(skor_baru, [0.2524, -0.4608, 1.1918, -0.1865,
                               -0.0770, 0.1300, 1.4770, -0.6520], atol=1e-4)
assert (kenaikan > 0).all()                 # semua nasabah skornya naik
assert terbesar == 5
assert abs(kenaikan.max() - 0.3675) < 1e-4
assert pindah == [] and len(pindah) == 0    # tidak ada yang menyeberang ke positif

print("\nKesimpulan: nasabah 7 skor tertinggi (1.1758), nasabah 8 terendah (-0.8757).")
print("Risiko (skor<0 & rasio utang>0.3): nasabah 2, 5, 8.")
print("What-if penghasilan +10% & utang -20% menaikkan semua skor; kenaikan terbesar")
print("nasabah 5 (+0.3675, terbantu utang besarnya), tetapi belum ada nasabah berskor")
print("<=0 yang menyeberang ke >0 (nasabah 5 paling dekat: -0.0770).")
print("439 OK: semua assert lulus.")
