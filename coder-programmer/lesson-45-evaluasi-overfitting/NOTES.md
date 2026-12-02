# L45 — Evaluasi Model dan Overfitting (AI & Machine Learning)
# Ringkasan materi: nilai model dari data BARU, bukan data latih — bagi train/test.
# Akurasi saja menyesatkan bila data tidak seimbang; pakai precision, recall, F1,
# confusion matrix. Overfitting = bagus di latih, buruk di data baru (selisih besar);
# underfitting = gagal bahkan di latih. Pencegahan: lebih banyak data, model lebih
# sederhana, validasi silang, regularisasi.
# Latihan (r1_overfitting.py): decision tree, dataset breast cancer (569 sampel,
# 30 fitur), split 80/20 (random_state 42), max_depth 2/5/15.
# Hasil (lihat output): depth 2 underfitting; depth 15 overfitting (latih ~100%,
# selisih latih-uji terbesar); depth 5 paling seimbang (akurasi uji tertinggi,
# selisih kecil). Assert pola overfitting lolos.
# Kuis Space: overfitting = model bagus di data latih tetapi buruk di data baru
# (jawaban benar).

# L45 Review 2 — Learning curve + cross-validation (Breast Cancer).
# Pohon tanpa batas: 20% data -> uji 0.912; 50% -> uji 0.921; 100% -> latih 1.000,
# uji 0.912, gap 0.088 (overfitting). 5-fold CV: 0.910 ± 0.019 (lebih stabil
# daripada satu split uji). Kejutan jujur: +15 fitur noise justru menaikkan uji
# ke 0.947 dan mengecilkan gap ke 0.053 pada undian ini — satu undian bukan bukti
# umum, jangan digeneralisasi. max_depth=5 mengecilkan gap (0.088 -> 0.072)
# sambil menaikkan akurasi uji (0.912 -> 0.921).
# Kesimpulan: gap latih-uji besar = overfitting; menyederhanakan model lebih
# membantu daripada sekadar menambah data; model final = pohon dibatasi +
# pemilihan kedalaman lewat CV.
# Kuis Review 2: latih 98% / uji 65% = overfitting; pilih model sederhana
# (latih 76% / uji 74%) atau sederhanakan/regularisasi model pertama (jawaban benar).

# L45 Review 3 — 4 model DecisionTree + 5-fold CV (Breast Cancer).
# (1) tanpa batas: latih 1.000, uji 0.912, CV 0.910 ± 0.019, gap 0.090 (menipu).
# (2) max_depth=4: latih 0.987, uji 0.939, CV 0.938 ± 0.018, gap 0.048 — TERBAIK.
# (3) min_samples_leaf=20: latih 0.947, uji 0.904, CV 0.905, gap 0.042.
# (4) depth=4 + leaf=20: sama dengan (3) — leaf sudah mengikat, depth tidak menambah.
# Kesimpulan: model pilihan (2); CV lebih dipercaya daripada satu split karena
# dataset kecil (uji hanya 114) — 5 lipatan memberi estimasi stabil.
# Kuis Review 3: latih 99% / uji 68% / CV ~70% -> sederhanakan model (batasi
# max_depth/min_samples_leaf) dan/atau tambah data (jawaban benar).
