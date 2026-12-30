# 541 — Regresi linear dari nol (AI & Machine Learning, Dasar, set)

## Konsep inti (kata sendiri)
Regresi linear memodelkan y=w*x+b dan mencari w,b yang meminimalkan mean squared error. Solusi tertutup least squares memberi jawaban eksak untuk satu fitur; gradient descent menurunkan error selangkah demi selangkah mengikuti gradien — cara umum yang tetap bekerja saat fitur banyak. Learning rate terlalu besar = melompat/divergen, terlalu kecil = lambat.

## Latihan
Berkas: main.py. Latihan dikerjakan lokal di folder ini saja — TANPA commit/push GitHub (instruksi run ini), jadi bagian "commit ke GitHub" pada teks latihan Space tidak dilakukan dan tidak diklaim dilakukan.

## Refleksi
- Berhasil: Kedua metode menemukan w=2,b=1 pada data persis dan w masuk akal pada data bernoise; MSE model < MSE tebakan nol.
- Gagal / batas jujur: Data sintetis kecil buatan sendiri; belum menyentuh normalisasi fitur atau data nyata.
- Coba besok: Tambah banyak fitur (regresi berganda) dan plot residual.

## Kuis
Pertanyaan Space: langkah paling efektif menguasai topik "Regresi linear dari nol"?
Jawaban saya: opsi indeks 1 — "Menulis ulang contoh dengan tangan, mengubahnya, dan menjelaskan ulang dengan kata sendiri".
Alasan: persis pola 3 langkah di materi Space dan yang dilakukan latihan ini (tulis dari nol, ubah variabel/uji batas, jelaskan di catatan ini); membaca/menghafal/menonton tanpa praktik tidak membangun kemampuan memakai topiknya.
