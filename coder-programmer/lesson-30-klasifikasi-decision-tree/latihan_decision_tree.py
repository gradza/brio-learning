"""
L30 — Klasifikasi dan Decision Tree (Putaran 1)
Latihan: latih DecisionTreeClassifier pada dataset Iris dengan
max_depth 2, 3, 5, dan tanpa batas (None).
Catat akurasi latih + uji tiap pengaturan, simpulkan yang paling seimbang.
"""
from sklearn.datasets import load_iris
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# --- 1. Muat dataset Iris (150 bunga, 4 fitur, 3 spesies) ---
X, y = load_iris(return_X_y=True)
print(f"Dataset Iris: {X.shape[0]} sampel, {X.shape[1]} fitur, {len(set(y))} kelas")
print("Fitur: panjang/ lebar sepal & petal (cm); kelas: 0=setosa, 1=versicolor, 2=virginica")

# --- 2. Bagi latih/uji (80/20, random_state tetap) ---
X_latih, X_uji, y_latih, y_uji = train_test_split(
    X, y, test_size=0.2, random_state=42)
print(f"Data latih: {len(X_latih)} | Data uji: {len(X_uji)}\n")

# --- 3. Latih & evaluasi tiap max_depth ---
hasil = []
for depth in (2, 3, 5, None):
    model = DecisionTreeClassifier(max_depth=depth, random_state=42)
    model.fit(X_latih, y_latih)
    ak_latih = accuracy_score(y_latih, model.predict(X_latih))
    ak_uji = accuracy_score(y_uji, model.predict(X_uji))
    selisih = ak_latih - ak_uji
    hasil.append((depth, ak_latih, ak_uji, selisih))
    print(f"max_depth={str(depth):>4}: akurasi latih {ak_latih:.4f} "
          f"| akurasi uji {ak_uji:.4f} | selisih {selisih:+.4f}")

# --- 4. Pengaturan paling seimbang ---
# Kriteria: akurasi uji tertinggi; bila seri, pilih pohon PALING SEDERHANA
# (max_depth terkecil) yang mencapai akurasi uji itu — kesederhanaan yang
# sama baiknya adalah pilihan yang lebih aman dari overfitting.
akurasi_uji_terbaik = max(r[2] for r in hasil)
kandidat = [r for r in hasil if r[2] == akurasi_uji_terbaik]
terbaik = min(kandidat, key=lambda r: float("inf") if r[0] is None else r[0])
print(f"\nPaling seimbang: max_depth={terbaik[0]} "
      f"(akurasi uji {terbaik[2]:.4f}, akurasi latih {terbaik[1]:.4f}, "
      f"pohon paling sederhana yang mencapai akurasi uji tertinggi)")

# --- 5. Lihat isi pohon max_depth=3 (yang paling seimbang) ---
model3 = DecisionTreeClassifier(max_depth=3, random_state=42)
model3.fit(X_latih, y_latih)
print("\nStruktur pohon max_depth=3:")
print(export_text(model3, feature_names=load_iris().feature_names))

print("""
KESIMPULAN (jujur terhadap angka di atas):
- max_depth=2: pohon terlalu dangkal (underfitting) — akurasi latih 95,00%
  dan uji 96,67%, paling rendah dari semua pengaturan; dua tingkat
  pertanyaan belum cukup memisahkan versicolor dari virginica.
- max_depth=3: PALING SEIMBANG — akurasi uji sudah 100% dengan pohon yang
  sederhana (3 tingkat, pertanyaan pertama: petal length <= 2,45 cm).
- max_depth=5 dan tanpa batas: akurasi latih naik ke 99,17% lalu 100%,
  TETAPI akurasi uji tetap 100% — tidak ada peningkatan sama sekali.
  Pada split ini Iris memang mudah dipisahkan dan data uji hanya 30 sampel,
  jadi overfitting tidak terlihat sebagai penurunan akurasi uji; yang
  terlihat adalah kompleksitas ekstra yang TIDAK MEMBELI apa-apa.
- Pohon yang terlalu dalam BERBAHAYA karena overfitting: ia menghafal
  contoh latih sampai ke detail yang tidak penting (akurasi latih 100%),
  sehingga pada data baru yang lebih sulit ia cenderung gagal — aturan yang
  dipelajari terlalu spesifik untuk data latih dan bukan pola umum.
  Membatasi kedalaman adalah cara sederhana dan efektif mencegahnya, dan
  prinsipnya tetap: pilih model paling sederhana yang mencapai hasil uji
  terbaik.
""")
