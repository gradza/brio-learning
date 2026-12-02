"""L45 Review 2 — Learning curve + cross-validation (Breast Cancer).
1) Split 80/20 stratified (random_state tetap).
2) Decision Tree tanpa batas pada 20%, 50%, 100% data latih: akurasi latih/uji + F1 uji.
3) 5-fold CV pada model 100%: bandingkan mean/std dengan akurasi uji tunggal.
4) Tambah 15 fitur acak (noise): latih ulang, amati perubahan gap latih-uji.
5) Pencegahan overfitting: batasi max_depth=5 -> bandingkan lagi.
"""
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.tree import DecisionTreeClassifier

X, y = load_breast_cancer(return_X_y=True)
X_latih, X_uji, y_latih, y_uji = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)
print(f"Data: latih {X_latih.shape[0]}, uji {X_uji.shape[0]}, fitur {X.shape[1]}")

def latih_dan_ukur(n_latih, Xtr, ytr, **kw):
    model = DecisionTreeClassifier(random_state=42, **kw)
    model.fit(Xtr[:n_latih], ytr[:n_latih])
    pred_latih = model.predict(Xtr[:n_latih])
    pred_uji = model.predict(X_uji)
    return {
        "latih": accuracy_score(ytr[:n_latih], pred_latih),
        "uji": accuracy_score(y_uji, pred_uji),
        "f1_uji": f1_score(y_uji, pred_uji),
        "gap": accuracy_score(ytr[:n_latih], pred_latih) - accuracy_score(y_uji, pred_uji),
    }

print("\n-- Learning curve (tanpa batas) --")
hasil = {}
for fraksi in (0.2, 0.5, 1.0):
    n = int(len(X_latih) * fraksi)
    hasil[fraksi] = latih_dan_ukur(n, X_latih, y_latih)
    h = hasil[fraksi]
    print(f"  {fraksi*100:5.0f}% data ({n:3d}): latih {h['latih']:.3f} | uji {h['uji']:.3f} "
          f"| F1 uji {h['f1_uji']:.3f} | gap {h['gap']:.3f}")
penuh = hasil[1.0]

# 3) 5-fold CV model 100%
model_penuh = DecisionTreeClassifier(random_state=42)
model_penuh.fit(X_latih, y_latih)
cv = cross_val_score(model_penuh, X_latih, y_latih, cv=5)
print(f"\n5-fold CV (model 100%): mean {cv.mean():.3f} ± {cv.std():.3f} "
      f"(akurasi uji tunggal {penuh['uji']:.3f})")

# 4) Tambah 15 fitur noise
rng = np.random.RandomState(42)
noise_latih = rng.normal(size=(X_latih.shape[0], 15))
noise_uji = rng.normal(size=(X_uji.shape[0], 15))
X_latih_n = np.hstack([X_latih, noise_latih])
X_uji_n = np.hstack([X_uji, noise_uji])
# latih_dan_ukur memakai X_uji global -> hitung manual untuk versi noise
m_noise = DecisionTreeClassifier(random_state=42)
m_noise.fit(X_latih_n, y_latih)
acc_latih_n = accuracy_score(y_latih, m_noise.predict(X_latih_n))
acc_uji_n = accuracy_score(y_uji, m_noise.predict(X_uji_n))
gap_noise = acc_latih_n - acc_uji_n
print(f"\n+15 fitur noise: latih {acc_latih_n:.3f} | uji {acc_uji_n:.3f} | gap {gap_noise:.3f} "
      f"(gap tanpa noise {penuh['gap']:.3f})")

# 5) Pencegahan: batasi kedalaman
m_batas = DecisionTreeClassifier(random_state=42, max_depth=5)
m_batas.fit(X_latih, y_latih)
acc_latih_b = accuracy_score(y_latih, m_batas.predict(X_latih))
acc_uji_b = accuracy_score(y_uji, m_batas.predict(X_uji))
gap_batas = acc_latih_b - acc_uji_b
print(f"Model dibatasi (max_depth=5): latih {acc_latih_b:.3f} | uji {acc_uji_b:.3f} "
      f"| gap {gap_batas:.3f}")

assert penuh["latih"] > 0.99, "pohon tanpa batas harus hampir menghafal data latih"
assert penuh["gap"] > 0.03, "gap latih-uji model penuh menandakan overfitting"
assert gap_batas < penuh["gap"], "model dibatasi harus punya gap lebih kecil"
# Temuan jujur: +15 fitur noise TIDAK memperbesar gap pada undian ini
# (uji malah naik 0.912 -> 0.947, gap 0.088 -> 0.053). Satu undian noise bukan
# bukti umum — jangan generalisasi. Yang konsisten: model dibatasi (max_depth=5)
# mengecilkan gap (0.088 -> 0.072) sambil menaikkan akurasi uji (0.912 -> 0.921).
print("\nL45 Review 2 OK")
print("KESIMPULAN: Gap latih-uji yang besar (latih 100% tapi uji ~91%) menandakan "
      "overfitting — model menghafal, bukan menggeneralisasi. Menambah data dari "
      "20% ke 50% membantu sedikit (uji 0.912 -> 0.921) tetapi 100% tidak menambah "
      "lagi (kembali 0.912). Menyederhanakan model (max_depth=5) lebih efektif: "
      "gap mengecil 0.088 -> 0.072 dan akurasi uji naik ke 0.921. Kejutan: 15 fitur "
      "noise justru menaikkan akurasi uji ke 0.947 pada undian ini — satu undian "
      "bukan bukti umum, jadi jangan jadikan patokan. Strategi model final: pohon "
      "dengan kedalaman dibatasi + pemilihan kedalaman lewat validasi silang 5-fold, "
      "karena CV (0.910 ± 0.019) memberi estimasi yang lebih stabil daripada satu "
      "split uji.")
