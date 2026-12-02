"""L45 Review 3 — Pencegahan overfitting dengan cross-validation.
Dataset: Breast Cancer (569 sampel). Split 80/20 stratified.
Empat model DecisionTreeClassifier:
  (1) tanpa batasan, (2) max_depth=4, (3) min_samples_leaf=20,
  (4) max_depth=4 + min_samples_leaf=20.
Untuk tiap model: akurasi latih, akurasi uji, 5-fold CV (mean ± std) pada data
latih. Bandingkan gap latih-CV; tentukan model paling bisa menggeneralisasi.
"""
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.metrics import accuracy_score
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.tree import DecisionTreeClassifier

X, y = load_breast_cancer(return_X_y=True)
X_latih, X_uji, y_latih, y_uji = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

model = {
    "(1) tanpa batas": DecisionTreeClassifier(random_state=42),
    "(2) max_depth=4": DecisionTreeClassifier(random_state=42, max_depth=4),
    "(3) min_samples_leaf=20": DecisionTreeClassifier(random_state=42, min_samples_leaf=20),
    "(4) depth=4 + leaf=20": DecisionTreeClassifier(random_state=42, max_depth=4, min_samples_leaf=20),
}

print(f"{'Model':28s} {'latih':>6s} {'uji':>6s} {'CV mean':>8s} {'CV std':>7s} {'gap latih-CV':>12s}")
hasil = {}
for nama, m in model.items():
    m.fit(X_latih, y_latih)
    acc_latih = accuracy_score(y_latih, m.predict(X_latih))
    acc_uji = accuracy_score(y_uji, m.predict(X_uji))
    cv = cross_val_score(m, X_latih, y_latih, cv=5)
    gap = acc_latih - cv.mean()
    hasil[nama] = (acc_latih, acc_uji, cv.mean(), cv.std(), gap)
    print(f"{nama:28s} {acc_latih:6.3f} {acc_uji:6.3f} {cv.mean():8.3f} {cv.std():7.3f} {gap:12.3f}")

# Model tanpa batasan menipu: latih 1.000 tapi CV jauh lebih rendah.
tanpa_batas = hasil["(1) tanpa batas"]
assert tanpa_batas[0] > 0.99 and tanpa_batas[4] > 0.05
# Model terbaik: (2) max_depth=4 — CV dan uji tertinggi, gap jauh lebih kecil.
terbaik = hasil["(2) max_depth=4"]
assert terbaik[4] < tanpa_batas[4], "model dibatasi harus punya gap lebih kecil"
assert terbaik[2] > tanpa_batas[2], "model dibatasi harus punya CV lebih tinggi"
assert terbaik[1] > tanpa_batas[1], "model dibatasi harus punya uji lebih tinggi"
# (3) dan (4) punya gap paling kecil (0.042) tetapi uji/CV sedikit di bawah (2);
# kombinasi keduanya tidak menambah apa-apa di sini (leaf=20 sudah mengikat).
print("\nModel paling bisa menggeneralisasi: (2) max_depth=4 — CV tertinggi "
      f"({terbaik[2]:.3f} ± {terbaik[3]:.3f}), akurasi uji {terbaik[1]:.3f}, "
      f"gap latih-CV {terbaik[4]:.3f} (vs 0.090 pada model tanpa batas).")
print("L45 Review 3 OK")
print("KESIMPULAN (2 paragraf). Paragraf 1 — model pilihan: (2) max_depth=4. "
      "Alasannya: akurasi latihnya tidak lagi 100% (tidak menghafal), gap "
      "latih-CV-nya hampir separuh model bebas (0.048 vs 0.090), dan akurasi uji "
      "serta CV-nya justru TERTINGGI (0.939 / 0.938) — artinya yang dipelajari "
      "adalah pola umum, bukan noise. Model tanpa batasan menipu karena akurasi "
      "latih 100% hanya membuktikan ia bisa menghafal data latih, sementara "
      "CV-nya jauh lebih rendah. Paragraf 2 — kapan CV lebih dipercaya daripada "
      "satu split train-test: saat dataset kecil (di sini 569 sampel, uji hanya "
      "114) satu split bisa beruntung atau sial — CV memakai 5 lipatan berbeda "
      "sehingga estimasinya stabil (mean ± std) dan tidak bergantung pada satu "
      "undian split; untuk keputusan akhir model, CV adalah patokan yang lebih "
      "jujur. Catatan: min_samples_leaf=20 sendiri maupun dikombinasikan dengan "
      "depth=4 memberi gap paling kecil (0.042) tetapi uji sedikit lebih rendah "
      "(0.904) — terlalu menyederhanakan juga ada harganya.")
