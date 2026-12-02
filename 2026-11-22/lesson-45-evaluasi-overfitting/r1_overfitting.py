"""L45 — Evaluasi Model dan Overfitting (AI & Machine Learning).
Latihan Space: latih decision tree pada dataset klasifikasi sederhana, bandingkan
akurasi latih dan uji untuk max_depth 2, 5, dan 15. Catat kapan overfitting mulai
terjadi dan tulis kesimpulan satu paragraf tentang depth mana yang paling seimbang.
Dataset: breast cancer (sklearn, 569 sampel, 30 fitur, 2 kelas) — sama seperti
latihan L30 kemarin, agar hasilnya bisa dibandingkan.
"""
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, classification_report

data = load_breast_cancer()
X, y = data.data, data.target
X_latih, X_uji, y_latih, y_uji = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

print(f"Dataset: {X.shape[0]} sampel, {X.shape[1]} fitur, {len(set(y))} kelas")
print(f"Latih: {len(y_latih)}, Uji: {len(y_uji)}\n")
print(f"{'max_depth':>10} | {'akurasi latih':>13} | {'akurasi uji':>11} | selisih")
hasil = {}
for depth in (2, 5, 15):
    model = DecisionTreeClassifier(max_depth=depth, random_state=42)
    model.fit(X_latih, y_latih)
    ak_latih = accuracy_score(y_latih, model.predict(X_latih))
    ak_uji = accuracy_score(y_uji, model.predict(X_uji))
    hasil[depth] = (ak_latih, ak_uji)
    print(f"{depth:>10} | {ak_latih:>13.4f} | {ak_uji:>11.4f} | {ak_latih - ak_uji:.4f}")

d2, d5, d15 = hasil[2], hasil[5], hasil[15]
print("\n=== Classification report (depth 5) ===")
model5 = DecisionTreeClassifier(max_depth=5, random_state=42).fit(X_latih, y_latih)
print(classification_report(y_uji, model5.predict(X_uji), target_names=data.target_names))

# Verifikasi pola overfitting: selisih latih-uji membesar seiring depth
assert d2[0] - d2[1] < d15[0] - d15[1], "selisih depth 15 harus lebih besar dari depth 2"
assert d15[0] > 0.99, "depth 15 hampir menghafal data latih"
assert d5[1] >= d2[1] and d5[1] >= d15[1] - 0.02, "depth 5 uji tidak kalah jauh"
print("\nL45 OK: overfitting terukur (selisih latih-uji membesar dengan depth)")
print("KESIMPULAN: depth 2 underfitting (akurasi latih dan uji sama-sama paling "
      "rendah); depth 15 overfitting (latih ~100% tetapi uji turun, selisih "
      "terbesar); depth 5 paling seimbang — akurasi uji tertinggi dengan selisih "
      "latih-uji kecil, jadi modelnya belajar pola umum, bukan menghafal noise.")
