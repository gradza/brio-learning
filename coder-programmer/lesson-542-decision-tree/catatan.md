# 542 — Klasifikasi dan decision tree (AI & Machine Learning, Dasar, set)

## Konsep inti (kata sendiri)
Klasifikasi memprediksi label kategori. Decision tree bertanya berurutan 'fitur <= ambang?' dan memilih pertanyaan yang paling menurunkan ketidakmurnian (Gini: 0 = semua label sama, 0,5 = campur rata dua kelas). Daun memberi label mayoritas. Pohon terlalu dalam menghafal data latih (overfit), jadi kedalaman dibatasi dan kualitas dinilai di data uji terpisah.

## Latihan
Berkas: main.py. Latihan dikerjakan lokal di folder ini saja — TANPA commit/push GitHub (instruksi run ini), jadi bagian "commit ke GitHub" pada teks latihan Space tidak dilakukan dan tidak diklaim dilakukan.

## Refleksi
- Berhasil: Tree dari nol mencapai akurasi latih 1,0 pada 8 baris dan memprediksi titik baru masuk akal; Gini terverifikasi.
- Gagal / batas jujur: Akurasi di data latih sendiri bukan bukti generalisasi; belum ada train/test split sungguhan.
- Coba besok: Buat train/test split, ukur akurasi uji, coba pruning.

## Kuis
Pertanyaan Space: langkah paling efektif menguasai topik "Klasifikasi dan decision tree"?
Jawaban saya: opsi indeks 1 — "Menulis ulang contoh dengan tangan, mengubahnya, dan menjelaskan ulang dengan kata sendiri".
Alasan: persis pola 3 langkah di materi Space dan yang dilakukan latihan ini (tulis dari nol, ubah variabel/uji batas, jelaskan di catatan ini); membaca/menghafal/menonton tanpa praktik tidak membangun kemampuan memakai topiknya.
