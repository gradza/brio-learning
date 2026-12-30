# 558 Neural Network Dasar

## Konsep (kata sendiri)
Neuron: jumlah berbobot + bias -> aktivasi non-linear (tanpa itu lapisan bertumpuk = satu transformasi linear). Forward menghasilkan prediksi, loss mengukur kesalahan, backprop+gradient descent memperbarui bobot searah penurunan loss per epoch; pantau validasi.

## Refleksi
XOR membuktikan kebutuhan lapisan tersembunyi+non-linearitas: satu garis tak bisa memisahkannya.

## Kuis
Fungsi aktivasi non-linear? Memungkinkan model mempelajari pola yang tidak linear (opsi indeks 1).

## Catatan jujur
MLP dari nol stdlib pada XOR; sklearn MLPClassifier/Iris tidak tersedia, perbandingan decision tree ada di 557. Tanpa commit GitHub.
