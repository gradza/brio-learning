# Review 439 r3 - NumPy citra (6,6,3).
# Broadcasting: vektor per-kanal bentuk (3,) disiarkan ke sumbu kanal terakhir
# citra (6,6,3) tanpa loop; bobot grayscale (3,) pada dot dengan sumbu terakhir
# menghasilkan (6,6); mask boolean (6,6) memilih piksel pada salinan (6,6,3)
# lewat pengindeksan boolean pada dua sumbu pertama.
import numpy as np

rng = np.random.default_rng(7)
citra = rng.integers(0, 256, size=(6, 6, 3))
print(f"1) Citra awal shape={citra.shape} rentang {citra.min()}-{citra.max()}")

normal = citra / 255.0
print(f"2) Normalisasi 0-1 shape={normal.shape} "
      f"rentang {normal.min():.3f}-{normal.max():.3f}")

bobot = np.array([0.299, 0.587, 0.114])
grayscale = normal @ bobot            # (6,6,3) @ (3,) -> (6,6)
print(f"3) Grayscale bobot {bobot} (jumlah {bobot.sum():.3f}) "
      f"shape={grayscale.shape}")
print(np.round(grayscale, 2))

faktor = np.array([1.10, 1.00, 0.90])  # broadcasting per kanal
cerah = np.clip(normal * faktor, 0.0, 1.0)
print(f"4) Cerah kanal x{faktor} clip max 1 shape={cerah.shape} "
      f"max={cerah.max():.3f}")

rata_kanal = normal.mean(axis=(0, 1))  # rata-rata atas baris+kolom per kanal
print(f"5) Rata-rata tiap kanal axis=(0,1): R={rata_kanal[0]:.4f} "
      f"G={rata_kanal[1]:.4f} B={rata_kanal[2]:.4f}")

mask = grayscale > 0.7
jumlah = int(mask.sum())
persen = 100 * jumlah / mask.size
salinan = normal.copy()
salinan[mask] = 1.0                   # piksel terang jadi putih di salinan
print(f"6) Mask grayscale>0.7: {jumlah}/{mask.size} piksel ({persen:.1f}%), "
      "diganti 1.0 di salinan")

assert citra.shape == (6, 6, 3) and normal.shape == (6, 6, 3)
assert grayscale.shape == (6, 6) and cerah.shape == (6, 6, 3)
assert abs(bobot.sum() - 1.0) < 1e-9
assert 0.0 <= normal.min() and normal.max() <= 1.0 and cerah.max() <= 1.0
assert np.allclose(rata_kanal, [normal[:, :, c].mean() for c in range(3)])
assert jumlah == int((grayscale > 0.7).sum())
assert np.all(salinan[mask] == 1.0)
assert np.allclose(salinan[~mask], normal[~mask])  # di luar mask tak berubah
print("SEMUA ASSERT LULUS.")
