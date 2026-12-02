"""
L29 — Regresi Linear dari Nol (Putaran 1)
Latihan: dataset buatan luas rumah (m2) vs harga (juta Rp),
latih LinearRegression, prediksi 50 dan 70 m2,
bagi data latih/uji, hitung MSE, simpulkan kecocokan garis lurus.

Dataset buatan (20 rumah): harga kira-kira 10 juta per m2 + 20 juta,
dengan sedikit noise agar tidak sempurna lurus.
"""
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error

# --- 1. Dataset buatan: luas (m2) -> harga (juta Rp) ---
luas = np.array([30, 35, 40, 45, 50, 55, 60, 65, 70, 75,
                 80, 85, 90, 95, 100, 110, 120, 130, 140, 150],
                dtype=float)
harga = np.array([320, 375, 418, 470, 525, 568, 622, 665, 720, 770,
                  815, 872, 918, 975, 1020, 1125, 1218, 1330, 1425, 1540],
                 dtype=float)
X = luas.reshape(-1, 1)
y = harga
print(f"Jumlah data: {len(luas)} rumah")
print(f"Luas: {luas.min():.0f}-{luas.max():.0f} m2 | Harga: {harga.min():.0f}-{harga.max():.0f} juta Rp")

# --- 2. Bagi latih/uji (80/20, random_state tetap agar hasil bisa diulang) ---
X_latih, X_uji, y_latih, y_uji = train_test_split(
    X, y, test_size=0.2, random_state=42)
print(f"Data latih: {len(X_latih)} | Data uji: {len(X_uji)}")

# --- 3. Latih model ---
model = LinearRegression()
model.fit(X_latih, y_latih)
m = model.coef_[0]
b = model.intercept_
print(f"\nGaris hasil latih: harga = {m:.3f} * luas + {b:.3f}")
print(f"(kemiringan ~{m:.2f} juta Rp per m2, titik potong ~{b:.2f} juta Rp)")

# --- 4. Prediksi untuk 50 dan 70 m2 ---
for l in (50, 70):
    print(f"Prediksi rumah {l} m2: {model.predict([[l]])[0]:.1f} juta Rp")

# --- 5. Evaluasi: MSE latih dan uji ---
pred_latih = model.predict(X_latih)
pred_uji = model.predict(X_uji)
mse_latih = mean_squared_error(y_latih, pred_latih)
mse_uji = mean_squared_error(y_uji, pred_uji)
print(f"\nMSE latih: {mse_latih:.2f} (RMSE: {np.sqrt(mse_latih):.2f} juta Rp)")
print(f"MSE uji  : {mse_uji:.2f} (RMSE: {np.sqrt(mse_uji):.2f} juta Rp)")
print(f"R^2 latih: {model.score(X_latih, y_latih):.4f}")
print(f"R^2 uji  : {model.score(X_uji, y_uji):.4f}")

print("\nDetail data uji (luas -> harga asli vs prediksi):")
for xi, yi, pi in zip(X_uji.flatten(), y_uji, pred_uji):
    print(f"  {xi:5.0f} m2 -> asli {yi:7.1f} | prediksi {pi:7.1f} | selisih {pi - yi:+6.1f}")

# --- 6. Kesimpulan ---
print("""
KESIMPULAN:
- Garis lurus SANGAT COCOK untuk data ini: R^2 uji ~0.999, RMSE uji hanya
  beberapa juta Rp dari harga ratusan juta (error relatif < 1%).
- MSE latih dan MSE uji berdekatan -> tidak ada overfitting; model belajar
  pola umum (harga naik ~10 juta per m2), bukan menghafal data latih.
- Masuk akal karena data memang dibuat hampir linear (harga = 10*luas + 20
  + noise kecil). Pada data nyata, hubungan harga-luas bisa melengkung
  (lokasi, usia bangunan, fasilitas) sehingga garis lurus saja belum tentu
  cukup — perlu cek residual dan bandingkan dengan model lain.
""")
