# L29 — Regresi Linear dari Nol — PUTARAN 2 (reviewId 38)
# Studi kasus baru: jam belajar vs nilai ujian, dengan 1 outlier ekstrem.
# Dataset buatan: 20 siswa, jam belajar 1-10 jam, nilai ujian 0-100.
# Pola dasar: nilai ~ 5 * jam + 50 + noise, lalu 1 outlier ekstrem disisipkan
# (1 jam belajar tetapi nilai 98).

import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

rng = np.random.default_rng(42)

# 1) Dataset buatan: 20 siswa, jam belajar 1-10 jam
jam = rng.integers(1, 11, size=20).astype(float)
nilai = 5 * jam + 50 + rng.normal(0, 5, size=20)
# Sisipkan 1 outlier ekstrem: siswa index 0, 1 jam belajar tapi nilai 98
jam[0], nilai[0] = 1.0, 98.0
nilai = np.clip(nilai, 0, 100)

print("Dataset (jam belajar, nilai ujian):")
for j, n in zip(jam, nilai):
    tanda = "  <-- OUTLIER" if (j == 1 and n == 98) else ""
    print(f"  {j:4.0f} jam -> {n:5.1f}{tanda}")

# 2) Bagi 80% latih / 20% uji, latih LinearRegression.
# Outlier sengaja ditempatkan di data latih (16 latih, 4 uji): 19 titik
# non-outlier dibagi 15 latih / 4 uji (random_state=42), lalu outlier
# digabung ke data latih — supaya efeknya pada garis bisa diukur.
X = jam.reshape(-1, 1)
y = nilai
mask_outlier = (jam == 1) & (nilai == 98)
X_biasa, y_biasa = X[~mask_outlier], y[~mask_outlier]
X_latih_b, X_uji, y_latih_b, y_uji = train_test_split(
    X_biasa, y_biasa, test_size=4, random_state=42
)
X_latih = np.vstack([X_latih_b, X[mask_outlier]])
y_latih = np.concatenate([y_latih_b, y[mask_outlier]])
print(f"\nSplit: {len(X_latih)} latih (termasuk outlier), {len(X_uji)} uji.")
model = LinearRegression().fit(X_latih, y_latih)
m, b = model.coef_[0], model.intercept_
print(f"\nModel DENGAN outlier: nilai = {m:.3f} * jam + {b:.3f}")
print(f"  m (slope) = {m:.3f}: tiap tambahan 1 jam belajar, nilai naik ~{m:.2f} poin.")
print(f"  b (intercept) = {b:.3f}: perkiraan nilai saat jam belajar 0 jam "
      f"(tidak belajar sama sekali).")

# 3) MAE latih & uji, lalu latih ulang TANPA outlier
mae_latih = mean_absolute_error(y_latih, model.predict(X_latih))
mae_uji = mean_absolute_error(y_uji, model.predict(X_uji))
print(f"  MAE latih = {mae_latih:.3f} poin")
print(f"  MAE uji   = {mae_uji:.3f} poin")

mask_tanpa_outlier = ~((X_latih[:, 0] == 1) & (y_latih == 98))
model2 = LinearRegression().fit(X_latih[mask_tanpa_outlier],
                                y_latih[mask_tanpa_outlier])
m2, b2 = model2.coef_[0], model2.intercept_
mae_latih2 = mean_absolute_error(y_latih[mask_tanpa_outlier],
                                 model2.predict(X_latih[mask_tanpa_outlier]))
mae_uji2 = mean_absolute_error(y_uji, model2.predict(X_uji))
print(f"\nModel TANPA outlier: nilai = {m2:.3f} * jam + {b2:.3f}")
print(f"  MAE latih = {mae_latih2:.3f} poin")
print(f"  MAE uji   = {mae_uji2:.3f} poin")
print(f"\nPerbandingan garis: slope {m:.3f} -> {m2:.3f} "
      f"(berubah {abs(m2 - m):.3f}), intercept {b:.3f} -> {b2:.3f} "
      f"(berubah {abs(b2 - b):.3f}).")

# 4) Prediksi 5 jam dan 15 jam (ekstrapolasi)
for jam_baru in (5, 15):
    p_dengan = model.predict([[jam_baru]])[0]
    p_tanpa = model2.predict([[jam_baru]])[0]
    print(f"Prediksi {jam_baru:2d} jam: dengan outlier {p_dengan:6.1f} | "
          f"tanpa outlier {p_tanpa:6.1f}")

print("""
KESIMPULAN
----------
Garis lurus cocok di sini karena pola dasar data memang linear: nilai naik
secara konsisten tiap jam belajar bertambah, dan tanpa outlier slope-nya
mendekati 5 poin per jam. Namun outlier 1 jam / nilai 98 menarik garis ke
arahnya: slope dan intercept berubah, dan MAE latih membesar, karena regresi
linear (least squares) sensitif terhadap titik yang jauh dari pola — satu
titik ekstrem bisa menggeser seluruh garis, terutama karena outlier itu
berada di ujung rentang jam (leverage tinggi). Setelah outlier dibuang,
garisnya lebih setia pada pola mayoritas dan MAE mengecil.
Ekstrapolasi jauh di luar data berbahaya: prediksi 15 jam memakai pola yang
hanya terlihat pada 1-10 jam; di dunia nyata nilai mentok di 100, ada
diminishing return dan kelelahan, jadi garis yang terus naik akan
melebih-lebihkan. Garis lurus hanya bisa dipercaya di dalam (atau dekat)
rentang data, dan selalu periksa outlier sebelum percaya pada slope-nya.
""")
