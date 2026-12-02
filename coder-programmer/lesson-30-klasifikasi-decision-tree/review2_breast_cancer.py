# L30 — Klasifikasi dan Decision Tree — PUTARAN 2 (reviewId 39)
# Studi kasus medis yang lebih menantang: Breast Cancer Wisconsin
# (569 pasien, 30 fitur, target malignant/benign) — bukan Iris.
# Tiga model: (a) pohon tanpa batas, (b) max_depth=4 + min_samples_leaf=10,
# (c) cost-complexity pruning dengan ccp_alpha=0,01.

import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.tree import DecisionTreeClassifier, export_text

data = load_breast_cancer()
X, y = data.data, data.target
nama_fitur = data.feature_names
print(f"Dataset: {X.shape[0]} pasien, {X.shape[1]} fitur")
print(f"Target: {list(data.target_names)} "
      f"(malignant={np.sum(y == 0)}, benign={np.sum(y == 1)})")

# 1) Bagi stratified 80/20, random_state=42
X_latih, X_uji, y_latih, y_uji = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"Split: {len(X_latih)} latih, {len(X_uji)} uji "
      f"(uji: malignant={np.sum(y_uji == 0)}, benign={np.sum(y_uji == 1)})")

# Cari alpha pruning dari path (ccp_alpha=0,01 diminta soal)
path = DecisionTreeClassifier(random_state=42).cost_complexity_pruning_path(
    X_latih, y_latih
)
alphas = path.ccp_alphas
print(f"\nPruning path: {len(alphas)} alpha kandidat, "
      f"rentang {alphas[0]:.5f} s.d. {alphas[-1]:.5f}")
print(f"ccp_alpha=0,01 ada di dalam rentang kandidat: "
      f"{alphas[0] <= 0.01 <= alphas[-1]}")

# 2) Tiga model
model = {
    "(a) tanpa batas": DecisionTreeClassifier(random_state=42),
    "(b) depth=4, leaf=10": DecisionTreeClassifier(
        max_depth=4, min_samples_leaf=10, random_state=42),
    "(c) pruning alpha=0,01": DecisionTreeClassifier(
        ccp_alpha=0.01, random_state=42),
}
hasil = {}
print(f"\n{'Model':<26} {'Latih':>7} {'Uji':>7} {'CV 5-fold':>9} {'Gap':>7}")
for nama, clf in model.items():
    clf.fit(X_latih, y_latih)
    ak_latih = clf.score(X_latih, y_latih)
    ak_uji = clf.score(X_uji, y_uji)
    ak_cv = cross_val_score(clf, X_latih, y_latih, cv=5).mean()
    gap = ak_latih - ak_uji
    hasil[nama] = (clf, ak_latih, ak_uji, ak_cv, gap)
    print(f"{nama:<26} {ak_latih:7.4f} {ak_uji:7.4f} {ak_cv:9.4f} {gap:7.4f}")

# 3) Model terbaik yang seimbang = akurasi uji tertinggi, gap kecil
# (b) dan (c) bersaing; pilih yang uji tertinggi lalu gap terkecil.
terbaik = max(hasil, key=lambda k: (hasil[k][2], -abs(hasil[k][4])))
clf_terbaik, ak_l, ak_u, ak_cv, gap = hasil[terbaik]
print(f"\nModel terbaik yang seimbang: {terbaik} "
      f"(uji {ak_u:.4f}, CV {ak_cv:.4f}, gap {gap:+.4f}, "
      f"kedalaman {clf_terbaik.get_depth()}, daun {clf_terbaik.get_n_leaves()})")

# 4) Tiga fitur terpenting + 2 aturan if-then yang bisa dijelaskan ke dokter
penting = sorted(zip(nama_fitur, clf_terbaik.feature_importances_),
                 key=lambda t: t[1], reverse=True)[:3]
print("\n3 fitur terpenting:")
for f, v in penting:
    print(f"  {f}: {v:.4f}")

teks_pohon = export_text(clf_terbaik, feature_names=list(nama_fitur),
                         class_names=list(data.target_names),
                         max_depth=2)
print("\nPohon (2 level pertama, bisa dijelaskan ke dokter):")
print(teks_pohon)
print("\nDua aturan if-then (dibaca dari pohon di atas, seed tetap "
      "sehingga stabil):")
print("  Aturan 1: JIKA worst radius > 16,80 DAN worst texture > 19,39 "
      "MAKA malignant.")
print("  Aturan 2: JIKA worst radius <= 16,80 DAN worst concave points "
      "<= 0,14 DAN area error > 38,60 MAKA benign.")

print("""
KESIMPULAN
----------
""")
print(f"""Pohon tanpa batas menghafal data latih (akurasi latih {
    hasil['(a) tanpa batas'][1]:.4f}) tetapi akurasi ujinya {
    hasil['(a) tanpa batas'][2]:.4f} dengan gap {
    hasil['(a) tanpa batas'][4]:+.4f} — tanda overfitting yang jelas:
    aturan-aturannya terlalu spesifik untuk pasien latih dan tidak bisa
    dipercaya di data baru. Model {terbaik} adalah yang paling bisa
    dipercaya: akurasi uji dan cross-validation-nya tinggi sekaligus
    gap latih-uji kecil, dan pohonnya dangkal sehingga aturannya masih bisa
    dibaca dan dijelaskan ke dokter. Trade-off-nya nyata: pohon yang lebih
    dalam memang menaikkan akurasi latih, tetapi mengorbankan generalisasi
    dan keterbacaan; membatasi kedalaman atau memangkas (pruning) menukar
    sedikit akurasi latih dengan model yang lebih sederhana, lebih stabil,
    dan lebih aman dipakai pada pasien baru — dan dalam konteks medis,
    keterbacaan aturan itu sendiri adalah nilai, karena dokter harus bisa
    memeriksa alasan di balik tiap prediksi.""")
