# NOTES — L29 Regresi Linear dari Nol (Putaran 1)

- **Pelajaran:** Regresi Linear dari Nol: Memprediksi Angka dengan Garis Lurus
- **Track:** AI & Machine Learning · Level: Pemula · XP: 50
- **Tanggal:** Sabtu 2026-11-21

## Ringkasan materi

1. **Regresi linear memprediksi angka kontinu** dengan garis lurus `y = m*x + b`:
   `x` fitur (luas rumah), `y` target (harga), `m` kemiringan, `b` titik potong.
2. **Mean Squared Error (MSE)** mengukur kualitas garis: rata-rata kuadrat selisih
   prediksi vs nilai sebenarnya. Semakin kecil, semakin dekat garis dengan data.
   Training = menyesuaikan `m` dan `b` agar error mengecil.
3. **Selalu pisahkan data latih dan data uji.** Model dilatih pada data latih, lalu
   diuji pada data yang belum pernah dilihat, supaya ketahuan apakah ia belajar
   pola umum atau hanya menghafal.
4. **Overfitting:** bagus di latih tapi buruk di uji = model tidak bisa dipercaya
   untuk data baru.
5. **Regresi linear adalah baseline yang jujur:** cepat, mudah dijelaskan, dan
   pembanding yang baik untuk model yang lebih rumit. Kalau model sederhana
   sudah cukup, jangan memaksakan yang kompleks.

## Latihan

**File:** `latihan_regresi_linear.py`
**Perintah:** `python3 latihan_regresi_linear.py`
**Dataset buatan:** 20 rumah, luas 30–150 m², harga 320–1540 juta Rp
(harga ≈ 10 juta/m² + 20 juta + noise kecil). Bagi latih/uji 80/20
(`train_test_split`, `random_state=42` → 16 latih, 4 uji).

**Output verifikasi (dijalankan, Python 3.12.3, numpy 1.26.4, scikit-learn 1.9.1):**

- Garis hasil latih: `harga = 10,104 × luas + 12,737` (juta Rp)
- Prediksi rumah 50 m²: **517,9 juta Rp**
- Prediksi rumah 70 m²: **720,0 juta Rp**
- MSE latih: 21,89 (RMSE 4,68 juta Rp) · MSE uji: 26,58 (RMSE 5,16 juta Rp)
- R² latih: 0,9998 · R² uji: 0,9999
- Detail data uji: 30 m² → asli 320 vs prediksi 315,9; 130 m² → 1330 vs 1326,2;
  110 m² → 1125 vs 1124,2; 35 m² → 375 vs 366,4.

**Kesimpulan:** garis lurus SANGAT COCOK untuk data ini (R² uji ~0,999, error
relatif < 1%). MSE latih dan uji berdekatan → tidak ada overfitting; model
belajar pola umum, bukan menghafal. Wajar, karena data memang dibuat hampir
linear. Pada data nyata, hubungan harga–luas bisa melengkung (lokasi, usia
bangunan, fasilitas) sehingga garis lurus saja belum tentu cukup — perlu cek
residual dan bandingkan dengan model lain.

## Kuis

**Soal:** Apa tugas utama dari regresi linear?

1. (0) Mengelompokkan gambar ke dalam kategori
2. (1) Menerjemahkan teks ke bahasa lain
3. (2) Memprediksi sebuah nilai angka yang kontinu, seperti harga
4. (3) Menghapus data yang tidak lengkap

**Jawabanku: indeks 2 — "Memprediksi sebuah nilai angka yang kontinu, seperti harga".**

**Penalaran (sebelum melihat kunci):** Regresi bekerja pada target numerik
kontinu — output-nya angka yang bisa berapa saja, misalnya harga rumah yang
baru saja saya prediksi (517,9 juta Rp untuk 50 m²). Pilihan 0 adalah
klasifikasi (jawaban berupa kategori, bukan angka). Pilihan 1 adalah tugas NLP
(translation). Pilihan 3 adalah langkah preprocessing, bukan tugas model.
Jadi hanya pilihan 2 yang sesuai definisi regresi.

**Cross-check:** `quizAnswer` di `lessons-2026-11-21.json` = **2** → cocok.

---

# Putaran 2 (reviewId 38) — jam belajar vs nilai ujian, outlier ekstrem

## Latihan

**File:** `review2_jam_belajar_outlier.py`
**Perintah:** `python3 review2_jam_belajar_outlier.py`
**Dataset buatan:** 20 siswa, jam belajar 1–10 jam, nilai ≈ 5 × jam + 50 +
noise (σ=5, seed 42), lalu 1 outlier ekstrem disisipkan: 1 jam belajar
tetapi nilai 98. Split 80/20: 16 latih (termasuk outlier, sengaja
ditempatkan di latih agar efeknya pada garis terukur) dan 4 uji.

**Output verifikasi (dijalankan, Python 3.12.3, numpy 1.26.4, scikit-learn 1.9.1):**

- Model DENGAN outlier: `nilai = 2,828 × jam + 65,482`
  - m = 2,828 → tiap tambahan 1 jam belajar, nilai naik ~2,83 poin.
  - b = 65,482 → perkiraan nilai saat jam belajar 0 jam.
  - MAE latih 5,141 · MAE uji 6,326
- Model TANPA outlier: `nilai = 4,356 × jam + 54,129`
  - MAE latih 2,127 · MAE uji 3,597
- Perbandingan: slope berubah 1,528 (2,828 → 4,356), intercept berubah
  11,352 (65,482 → 54,129). **Ya, outlier mengubah prediksi secara besar**
  — satu titik ekstrem memangkas slope hampir sepertiga dan menggeser
  intercept 11 poin, karena least squares sensitif terhadap titik jauh dari
  pola, apalagi outlier ini di ujung rentang jam (leverage tinggi).
- Prediksi 5 jam belajar: 79,6 (dengan outlier) vs 75,9 (tanpa outlier).
- Prediksi 15 jam belajar (ekstrapolasi, di luar rentang 1–10 jam): 107,9
  vs 119,5 — **keduanya di atas 100, nilai yang mustahil** untuk ujian
  berskala 0–100.

**Kesimpulan:** garis lurus cocok selama pola dasarnya linear (tanpa outlier
slope mendekati 5 poin/jam, sesuai data yang dibuat), tetapi satu outlier
saja sudah cukup menggeser garis secara besar dan menaikkan MAE latih dari
2,13 menjadi 5,14 — selalu periksa outlier sebelum percaya pada slope.
Ekstrapolasi jauh di luar data berbahaya: prediksi 15 jam memakai pola yang
hanya terlihat pada 1–10 jam, padahal di dunia nyata nilai mentok di 100
dan ada diminishing return/kelelahan, sehingga garis yang terus naik akan
melebih-lebihkan. Garis lurus hanya bisa dipercaya di dalam atau dekat
rentang data.

## Kuis baru (reviewId 38)

**Soal:** Model `y = 4x + 55` memprediksi nilai ujian (y) dari jam belajar
(x). Jika siswa menambah waktu belajar 3 jam, berapa perkiraan kenaikan
nilainya dan apa arti angka 55?

1. (0) Naik 4 poin; 55 adalah nilai maksimum yang bisa dicapai
2. (1) Naik 12 poin; 55 adalah perkiraan nilai saat jam belajar 0 jam
3. (2) Naik 55 poin; 4 adalah nilai awal sebelum belajar
4. (3) Naik 15 poin; 55 adalah rata-rata nilai seluruh siswa

**Jawabanku: indeks 1 — "Naik 12 poin; 55 adalah perkiraan nilai saat jam belajar 0 jam".**

**Penalaran (sebelum melihat kunci):** Slope m = 4 artinya tiap 1 jam
tambahan menaikkan nilai 4 poin, jadi 3 jam → 4 × 3 = 12 poin. Intercept
b = 55 adalah nilai y saat x = 0, yaitu perkiraan nilai tanpa belajar sama
sekali — bukan nilai maksimum (garisnya terus naik) dan bukan rata-rata
siswa. Pilihan 0 salah hitung (4, bukan 4 × 3) dan salah arti 55. Pilihan 2
menukar peran slope dan intercept. Pilihan 3 mengarang 15 poin (4 + 11?)
dan mengartikan 55 sebagai rata-rata, padahal intercept bukan rata-rata.

**Cross-check:** JSON `lessons-2026-11-21.json` tidak menyimpan kunci kuis
review (hanya data pelajaran) → tidak ada cross-check otomatis; jawaban
di atas murni dari penalaran dan konsisten dengan latihan (slope =
kenaikan per satuan x; intercept = nilai saat x = 0).

---

# Putaran 3 (reviewId 56) — jam belajar vs nilai ujian, outlier baru (2 jam, nilai 95)

## Latihan

**File:** `review3_jam_belajar_outlier_baru.py` (+ plot `review3_scatter_jam_belajar.png`)
**Perintah:** `python3 review3_jam_belajar_outlier_baru.py`
**Dataset buatan (BARU, beda dari Putaran 2):** 20 siswa, jam belajar
uniform 1–10 jam (`RandomState(42)`), nilai ≈ 5 × jam + 50 + noise
(σ=5), lalu 1 outlier disisipkan: siswa yang belajar 2,0 jam tetapi
nilainya 95 (menggantikan titik terdekat, 2,4 jam / 69,3). Split 80/20
(`random_state=42` → 16 latih, 4 uji); outlier jatuh di data latih,
jadi efeknya pada garis terukur.

**Output verifikasi (dijalankan, numpy 1.26.4, scikit-learn 1.9.1,
matplotlib 3.6.3):**

- Model DENGAN outlier: `nilai = 4,032 × jam + 54,786`
  - m = 4,032 → tiap tambahan 1 jam belajar, nilai naik ~4,03 poin.
  - b = 54,786 → perkiraan nilai saat jam belajar 0 jam.
  - MAE latih 5,711 · RMSE latih 9,190 · MAE uji 5,829 · RMSE uji 5,899.
- Model TANPA outlier: `nilai = 4,943 × jam + 47,932`
  - MAE latih 2,692 · RMSE latih 3,223.
  - Perubahan: slope +0,911 (4,032 → 4,943), intercept −6,854
    (54,786 → 47,932). Satu outlier memangkas slope ~18% dan menggeser
    intercept hampir 7 poin; RMSE latih membengkak dari 3,22 menjadi 9,19
    karena least squares sangat sensitif pada titik jauh dari pola.
- Prediksi 4 jam belajar (interpolasi, di dalam rentang 1–10 jam): 70,9
  (dengan outlier) vs 67,7 (tanpa outlier).
- Prediksi 15 jam belajar (ekstrapolasi, di luar rentang): 115,3 vs
  122,1 — **keduanya di atas 100, nilai yang mustahil** untuk ujian
  berskala 0–100. Garis lurus tidak tahu ada batas atas, dan di dunia
  nyata ada diminishing return/kelelahan, jadi ekstrapolasi sejauh ini
  tidak dapat dipercaya.
- MAE latih (5,71) vs MAE uji (5,83) berdekatan → tidak ada overfitting
  berat; error uji yang mirip justru menunjukkan modelnya stabil, hanya
  saja errornya membesar karena outlier di latih menarik garis.
- Plot: scatter data + kedua garis regresi + garis batas 100, dibuat
  dengan **matplotlib 3.6.3** (tersedia, tidak perlu pip install),
  disimpan sebagai `review3_scatter_jam_belajar.png` (64 KB).

**Kesimpulan:** garis lurus cukup cocok selama pola dasarnya linear
(tanpa outlier slope 4,94 poin/jam, dekat pola asli 5 poin/jam, MAE
latih 2,69), tetapi satu outlier saja sudah menggeser garis secara besar
dan menaikkan RMSE latih dari 3,22 menjadi 9,19 — selalu periksa outlier
sebelum percaya pada slope. Model ini tidak boleh dipakai di luar rentang
data: prediksi 15 jam melewati batas 100 yang mustahil. Pakai hanya untuk
interpolasi di sekitar 1–10 jam belajar.

## Kuis baru (reviewId 56)

**Soal:** Sebuah model regresi linear dilatih dengan data jam belajar
1–10 jam. Error pada data latih sangat kecil, tetapi error pada data uji
jauh lebih besar. Apa kesimpulan yang paling tepat?

1. (0) Model sudah sempurna karena error pada data latihnya kecil
2. (1) Model kemungkinan terlalu mengikuti data latih sehingga tidak dapat digeneralisasi dengan baik ke data baru
3. (2) Data uji pasti salah dan harus dihapus semua
4. (3) Regresi linear tidak bisa dipakai sama sekali untuk memprediksi angka

**Jawabanku: indeks 1 — "Model kemungkinan terlalu mengikuti data latih sehingga tidak dapat digeneralisasi dengan baik ke data baru".**

**Penalaran (sebelum melihat kunci):** Error latih kecil + error uji jauh
lebih besar adalah definisi overfitting — model menghafal pola spesifik
data latih, bukan pola umum. Ini kebalikan dari yang saya ukur di latihan
ini (MAE latih 5,71 vs uji 5,83, berdekatan = sehat), jadi saya tahu
seperti apa pola yang sehat dan pola yang tidak. Pilihan 0 salah karena
error latih kecil saja tidak membuktikan apa-apa tentang data baru.
Pilihan 2 menyalahkan data tanpa bukti — data uji adalah cermin yang
jujur, bukan yang rusak. Pilihan 3 terlalu ekstrem: regresi linear tetap
sahih untuk prediksi angka (saya baru saja memakainya dengan MAE ~2,7
tanpa outlier); yang bermasalah adalah model yang overfitting, bukan
metodenya.

**Cross-check:** JSON `lessons-2026-11-21.json` tidak menyimpan kunci kuis
review (hanya data pelajaran) → tidak ada cross-check otomatis; jawaban
di atas murni dari penalaran dan konsisten dengan angka latihan Putaran 3
ini.
