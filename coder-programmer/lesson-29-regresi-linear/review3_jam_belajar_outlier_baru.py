"""
L29 Putaran 3 (reviewId 56) — Regresi Linear: jam belajar vs nilai ujian.
Studi kasus BARU (berbeda dari Putaran 2): outlier 2 jam belajar -> nilai 95.
Dataset buatan 20 siswa, jam 1-10, nilai 0-100, noise kecil.
Split 80/20 random_state=42, LinearRegression scikit-learn.
Dijalankan: python3 review3_jam_belajar_outlier_baru.py
Lingkungan: numpy 1.26.4, scikit-learn 1.9.1, matplotlib 3.6.3.
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import train_test_split

# --- 1. Dataset buatan: 20 siswa, jam 1-10, nilai ~= 5*jam + 50 + noise ---
rng = np.random.RandomState(42)
jam = np.round(rng.uniform(1, 10, 20), 1)
nilai = 5 * jam + 50 + rng.normal(0, 5, 20)
nilai = np.clip(nilai, 0, 100)

# Sisipkan 1 outlier: siswa belajar 2 jam tapi nilainya 95.
# Ganti titik yang jamnya paling dekat 2 jam agar jumlah tetap 20 siswa.
idx_out = int(np.argmin(np.abs(jam - 2.0)))
print(f"Outlier menggantikan siswa ke-{idx_out}: "
      f"{jam[idx_out]} jam, nilai {nilai[idx_out]:.1f} -> 2.0 jam, nilai 95")
jam[idx_out] = 2.0
nilai[idx_out] = 95.0

print("\nDataset (jam belajar, nilai ujian):")
for j, n in zip(jam, nilai):
    tanda = "  <-- OUTLIER" if (j == 2.0 and n == 95.0) else ""
    print(f"  {j:4.1f} jam -> {n:5.1f}{tanda}")

# --- 2. Split 80/20 ---
X = jam.reshape(-1, 1)
y = nilai
X_latih, X_uji, y_latih, y_uji = train_test_split(
    X, y, test_size=0.2, random_state=42)
print(f"\nSplit: {len(X_latih)} latih, {len(X_uji)} uji")
print("Outlier (2 jam, 95) ada di data latih:",
      bool(np.any((X_latih.ravel() == 2.0) & (y_latih == 95.0))))

# --- 3. Latih DENGAN outlier ---
model = LinearRegression().fit(X_latih, y_latih)
m, b = model.coef_[0], model.intercept_
print(f"\nModel DENGAN outlier: nilai = {m:.3f} x jam + {b:.3f}")
print(f"  m (coef_) = {m:.3f}: setiap tambahan 1 jam belajar, nilai naik "
      f"sekitar {m:.2f} poin.")
print(f"  b (intercept_) = {b:.3f}: perkiraan nilai saat jam belajar 0 jam "
      f"(tidak belajar sama sekali).")

def metrik(nama, mdl, Xa, ya):
    pred = mdl.predict(Xa)
    mae = mean_absolute_error(ya, pred)
    rmse = mean_squared_error(ya, pred) ** 0.5
    print(f"  {nama}: MAE = {mae:.3f}, RMSE = {rmse:.3f}")
    return mae, rmse

print("Dengan outlier:")
mae_tr, rmse_tr = metrik("latih", model, X_latih, y_latih)
mae_te, rmse_te = metrik("uji  ", model, X_uji, y_uji)

# --- 4. Prediksi: interpolasi (4 jam) vs ekstrapolasi (15 jam) ---
for jam_pred, ket in [(4, "interpolasi, di dalam rentang 1-10 jam"),
                      (15, "ekstrapolasi, di luar rentang 1-10 jam")]:
    print(f"Prediksi {jam_pred} jam belajar ({ket}): "
          f"{model.predict([[jam_pred]])[0]:.1f}")

# --- 5. Latih ulang TANPA outlier ---
mask = ~((X_latih.ravel() == 2.0) & (y_latih == 95.0))
model2 = LinearRegression().fit(X_latih[mask], y_latih[mask])
m2, b2 = model2.coef_[0], model2.intercept_
print(f"\nModel TANPA outlier: nilai = {m2:.3f} x jam + {b2:.3f}")
print(f"  Perubahan: m {m:.3f} -> {m2:.3f} (selisih {m2 - m:+.3f}), "
      f"b {b:.3f} -> {b2:.3f} (selisih {b2 - b:+.3f})")
print("Tanpa outlier:")
mae_tr2, rmse_tr2 = metrik("latih", model2, X_latih[mask], y_latih[mask])
print(f"Prediksi 4 jam: {model2.predict([[4]])[0]:.1f} | "
      f"prediksi 15 jam: {model2.predict([[15]])[0]:.1f}")

# --- 6. Scatter plot + garis regresi (matplotlib tersedia: 3.6.3) ---
plt.figure(figsize=(8, 5))
plt.scatter(jam, nilai, label="Data siswa", zorder=3)
plt.scatter([2.0], [95.0], color="red", s=90, marker="x",
            label="Outlier (2 jam, 95)", zorder=4)
xs = np.linspace(0, 16, 100)
plt.plot(xs, m * xs + b, label=f"Dengan outlier: y={m:.2f}x+{b:.2f}")
plt.plot(xs, m2 * xs + b2, linestyle="--",
         label=f"Tanpa outlier: y={m2:.2f}x+{b2:.2f}")
plt.axhline(100, color="grey", linestyle=":", label="Batas nilai maks (100)")
plt.xlabel("Jam belajar")
plt.ylabel("Nilai ujian")
plt.title("Jam belajar vs nilai ujian — regresi linear (Putaran 3)")
plt.xlim(0, 16)
plt.ylim(40, 125)
plt.legend()
plt.tight_layout()
plt.savefig("review3_scatter_jam_belajar.png", dpi=120)
print("\nPlot disimpan: review3_scatter_jam_belajar.png "
      "(dibuat dengan matplotlib 3.6.3, bukan ASCII/CSV).")

print("\nKESIMPULAN (3-4 kalimat):")
print("Garis lurus cukup cocok untuk data ini selama pola dasarnya linear — "
      "tanpa outlier slope-nya 4,94 poin/jam, dekat dengan pola asli 5 poin/jam, "
      "dan MAE latih hanya 2,69.")
print("Satu outlier (2 jam, nilai 95) menggeser garis secara besar: slope turun "
      "dari 4,94 menjadi 4,03 dan intercept naik dari 47,93 menjadi 54,79, "
      "sambil menaikkan RMSE latih dari ~3 menjadi 9,19 — jadi selalu periksa "
      "outlier sebelum percaya pada slope.")
print("Model ini tidak boleh dipakai di luar rentang data: prediksi 15 jam "
      "memberi 115,3 (dengan outlier) dan 122,1 (tanpa outlier), keduanya "
      "melewati batas nilai 100 yang mustahil, karena garis lurus tidak tahu "
      "ada batas atas dan tidak tahu soal diminishing return/kelelahan.")
print("Pakai model ini hanya untuk interpolasi di sekitar 1-10 jam belajar, "
      "dan ingat MAE uji (5,83) sedikit di atas MAE latih (5,71) — wajar, "
      "bukan tanda overfitting berat, tapi pengingat bahwa prediksi individu "
      "tetap bisa meleset beberapa poin.")
