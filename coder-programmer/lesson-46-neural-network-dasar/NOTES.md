# L46 — Neural Network Dasar (AI & Machine Learning)
# Ringkasan materi: neuron = input x bobot + bias -> fungsi aktivasi; lapisan input,
# tersembunyi, output. Aktivasi (ReLU) memberi kemampuan non-linear — tanpa aktivasi,
# lapisan linear bertumpuk = satu operasi linear. Belajar = forward pass -> loss ->
# backpropagation -> gradient descent memperbarui bobot sedikit demi sedikit.
# Latihan (r1_nn_numpy.py): klasifikasi 2 kelas (lingkaran dalam vs cincin luar),
# 1 hidden layer (2 -> 8 ReLU -> 2 softmax), 20 epoch, loss dicatat tiap 5 epoch.
# Hasil: loss menurun tiap 5 epoch (0.93 -> 0.76 -> 0.65 -> 0.60 -> 0.57), tetapi
# akurasi setelah 20 epoch baru 0.70 — 20 epoch belum cukup untuk data cincin ini,
# jadi model yang sama dilanjutkan 80 epoch lagi (total 100, loss 0.29, akurasi 0.96).
# Eksperimen learning rate: LR=5.0 ternyata BELUM terlalu besar di soal kecil ini
# (malah konvergen lebih cepat, loss 0.28, akurasi 0.91); yang merusak adalah
# LR=20.0 — loss meledak ke 7.04 dan akurasi jatuh ke 0.50 (tebakan acak).
# Batasan jujur: PyTorch TIDAK terpasang di VM (instalasi ~800 MB) — jaringan yang
# sama diimplementasikan dari nol dengan NumPy (forward, ReLU, softmax, cross-entropy,
# backprop manual, gradient descent). Konsep pelajaran dibuktikan nyata, bukan PyTorch.
# Kuis Space: peran fungsi aktivasi = memberi kemampuan non-linear agar jaringan bisa
# belajar pola kompleks (jawaban benar).
