# L46 Review 2 — Kapasitas neural network (make_circles, 600 sampel).
# PyTorch TIDAK terinstal -> kedua model diimplementasikan dari nol di NumPy
# (forward + backprop manual + Adam + CrossEntropy). Setelah 40 epoch (sesuai
# spesifikasi): A (1 hidden, 4 neuron) uji 0.792, B (2 hidden, 16+8) uji 0.833 —
# B lebih baik, tetapi KEDUA model masih belajar (loss masih turun), jadi 40 epoch
# belum cukup untuk konvergensi penuh. Lanjutan +80 epoch: B mencapai >= 0.90,
# membuktikan kapasitasnya. Backprop: gradien mengalir mundur lewat aturan
# rantai — lapisan awal belajar fitur dasar, lapisan akhir kombinasinya.
# Inisialisasi nol dilarang: semua neuron satu lapisan menerima gradien identik
# dan belajar fitur yang sama.
# Kuis Review 2: inisialisasi nol -> semua neuron satu lapisan menerima gradien
# identik dan belajar fitur yang sama, lapisan menjadi tidak berguna (jawaban benar).

# L46 Review 3 — Aktivasi non-linear (make_moons, 200 sampel, noise=0.2).
# PyTorch TIDAK terinstal -> NumPy dari nol (backprop manual + Adam).
# 50 epoch: A (tanpa hidden) latih 0.475, B (ReLU) 0.838, C (linear) 0.831.
# C tampak jauh lebih baik dari A pada 50 epoch — ARTEFAK OPTIMASI (C punya 42
# parameter vs 6, Adam menggerakkan fungsi gabungannya lebih cepat), bukan kapasitas.
# Setelah 200 epoch: A 0.825, C 0.831 (setara — keduanya linear), B 0.881.
# B mentok di 0.881 bahkan sampai 400 epoch (noise 0.2 membuat bulan sabit
# tumpang tindih — plafon bukan 100%). Kesimpulan: dua lapisan linear ditumpuk
# tetap satu fungsi linear; ReLU-lah yang membentuk batas melengkung.
# Kuis Review 3: sigmoid dalam + loss berhenti + bobot awal tidak berubah =
# vanishing gradient (jawaban benar).
