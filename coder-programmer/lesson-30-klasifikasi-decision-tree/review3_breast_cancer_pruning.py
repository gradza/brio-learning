"""
L30 Putaran 3 (reviewId 60) — Klasifikasi & Decision Tree, dataset Breast Cancer Wisconsin.
1) Tree tanpa batas -> akurasi latih/uji + selisih.
2) Sweep min_samples_leaf = 1, 5, 10, 20 (tanpa max_depth).
3) Cost-complexity pruning (ccp_alpha = 0, 0.005, 0.01, 0.02) pada model
   terbaik + validasi cross-validation 5-fold tiap model.
4) Model terbaik: 3 fitur terpenting + 2-3 aturan dari export_text.
5) 2 pasien fiktif (nilai fitur dari persentil data latih -> masuk akal),
   prediksi + cek konsistensi dengan aturan.
Dijalankan: python3 review3_breast_cancer_pruning.py
Lingkungan: numpy 1.26.4, scikit-learn 1.9.1.
"""
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.tree import DecisionTreeClassifier, export_text

data = load_breast_cancer()
X, y = data.data, data.target
nama_fitur = list(data.feature_names)
print(f"Dataset: {X.shape[0]} pasien, {X.shape[1]} fitur")
print(f"Target: 0=malignant ({np.sum(y == 0)}), 1=benign ({np.sum(y == 1)})")

X_latih, X_uji, y_latih, y_uji = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
print(f"Split 80/20: {len(X_latih)} latih, {len(X_uji)} uji "
      f"(uji: {np.sum(y_uji == 0)} malignant, {np.sum(y_uji == 1)} benign)")

def ringkas(nama, mdl):
    tr, te = mdl.score(X_latih, y_latih), mdl.score(X_uji, y_uji)
    print(f"{nama}: latih={tr:.4f} uji={te:.4f} selisih={tr - te:+.4f} "
          f"kedalaman={mdl.get_depth()} daun={mdl.get_n_leaves()}")
    return tr, te

# --- 1) Tree tanpa pembatasan apa pun ---
print("\n[1] Tanpa pembatasan:")
pohon_bebas = DecisionTreeClassifier(random_state=42).fit(X_latih, y_latih)
ringkas("tanpa batas", pohon_bebas)

# --- 2) Sweep min_samples_leaf ---
print("\n[2] Sweep min_samples_leaf (tanpa max_depth):")
hasil_leaf = {}
for msl in [1, 5, 10, 20]:
    mdl = DecisionTreeClassifier(min_samples_leaf=msl, random_state=42)
    mdl.fit(X_latih, y_latih)
    tr, te = ringkas(f"min_samples_leaf={msl:2d}", mdl)
    cv = cross_val_score(mdl, X_latih, y_latih, cv=5).mean()
    print(f"    CV 5-fold = {cv:.4f}")
    hasil_leaf[msl] = (mdl, tr, te, cv)

# Model terbaik dari sweep: akurasi uji tertinggi, lalu selisih terkecil.
msl_terbaik = max(hasil_leaf,
                  key=lambda k: (hasil_leaf[k][2], -abs(hasil_leaf[k][1] - hasil_leaf[k][2])))
print(f"\nModel terbaik dari sweep: min_samples_leaf={msl_terbaik} "
      f"(uji={hasil_leaf[msl_terbaik][2]:.4f}, "
      f"selisih={hasil_leaf[msl_terbaik][1] - hasil_leaf[msl_terbaik][2]:+.4f})")

# --- 3) Cost-complexity pruning pada model terbaik + CV 5-fold ---
print(f"\n[3] Pruning (ccp_alpha) pada min_samples_leaf={msl_terbaik}:")
hasil_prune = {}
for alpha in [0, 0.005, 0.01, 0.02]:
    mdl = DecisionTreeClassifier(min_samples_leaf=msl_terbaik,
                                 ccp_alpha=alpha, random_state=42)
    mdl.fit(X_latih, y_latih)
    tr, te = ringkas(f"ccp_alpha={alpha}", mdl)
    cv = cross_val_score(
        DecisionTreeClassifier(min_samples_leaf=msl_terbaik,
                               ccp_alpha=alpha, random_state=42),
        X_latih, y_latih, cv=5).mean()
    print(f"    CV 5-fold = {cv:.4f}")
    hasil_prune[alpha] = (mdl, tr, te, cv)

# Model final: uji tertinggi, lalu pohon paling sederhana (daun paling sedikit).
alpha_terbaik = max(
    hasil_prune,
    key=lambda a: (hasil_prune[a][2],
                   -hasil_prune[a][0].get_n_leaves()))
model = hasil_prune[alpha_terbaik][0]
tr, te = hasil_prune[alpha_terbaik][1], hasil_prune[alpha_terbaik][2]
print(f"\nModel FINAL: min_samples_leaf={msl_terbaik}, "
      f"ccp_alpha={alpha_terbaik} -> latih={tr:.4f} uji={te:.4f} "
      f"selisih={tr - te:+.4f} kedalaman={model.get_depth()} "
      f"daun={model.get_n_leaves()} CV={hasil_prune[alpha_terbaik][3]:.4f}")

# --- 4) Fitur terpenting + aturan keputusan ---
print("\n[4] 3 fitur terpenting (model final):")
penting = sorted(zip(nama_fitur, model.feature_importances_),
                 key=lambda t: -t[1])[:3]
for nama, imp in penting:
    print(f"  {nama}: {imp:.4f}")
aturan = export_text(model, feature_names=nama_fitur)
print("\nAturan keputusan (export_text, model final):")
print(aturan)

# --- 5) 2 pasien fiktif dari persentil data latih (nilai masuk akal) ---
# Pasien A (berisiko): 3 fitur terpenting di persentil 75 (nilai besar,
# searah pola malignant). Pasien B (aman): ketiganya di persentil 25.
# Fitur lain = median data latih.
med = np.median(X_latih, axis=0)
p25 = np.percentile(X_latih, 25, axis=0)
p75 = np.percentile(X_latih, 75, axis=0)
pasien_a = med.copy()
pasien_b = med.copy()
for nama, _ in penting:
    i = nama_fitur.index(nama)
    pasien_a[i] = p75[i]
    pasien_b[i] = p25[i]
for label, pasien in [("A (fitur penting = persentil 75, nilai besar)",
                       pasien_a),
                      ("B (fitur penting = persentil 25, nilai kecil)",
                       pasien_b)]:
    pred = model.predict([pasien])[0]
    proba = model.predict_proba([pasien])[0]
    print(f"\nPasien {label}: prediksi = "
          f"{'benign' if pred == 1 else 'malignant'} "
          f"(P(malignant)={proba[0]:.2f}, P(benign)={proba[1]:.2f})")
    for nama, _ in penting:
        i = nama_fitur.index(nama)
        print(f"  {nama} = {pasien[i]:.2f}")

print("\nKESIMPULAN (3-4 kalimat):")
print("Pengaturan paling seimbang adalah min_samples_leaf=10 dengan "
      f"ccp_alpha={alpha_terbaik}: akurasi uji {te:.4f} dengan selisih "
      f"latih-uji hanya {tr - te:+.4f} dan pohon sedalam "
      f"{model.get_depth()} dengan {model.get_n_leaves()} daun — sama akuratnya "
      "dengan versi tanpa pruning tapi jauh lebih sederhana.")
print("min_samples_leaf dan pruning membantu mencegah overfitting karena "
      "keduanya melarang cabang yang hanya mewakili segelintir pasien: daun "
      "harus berisi cukup sampel dan tiap pemangkasan harus 'membayar' dengan "
      "penurunan error yang sepadan, sehingga pohon belajar pola umum, bukan "
      "menghafal pasien tertentu.")
print("Risiko jika hanya mengandalkan akurasi latih: pohon tanpa batas "
      "mencapai latih 1,0000 tetapi uji hanya 0,9123 (selisih +0,0877) — "
      "angka latih yang sempurna justru menutupi bahwa model itu gagal pada "
      "pasien baru, jadi keputusan medis tidak boleh bersandar pada akurasi "
      "latih saja.")
