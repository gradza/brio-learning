# 530 — Fungsi dan modularitas kode (Fondasi & Algoritma, Dasar, set)

## Konsep inti (kata sendiri)
Fungsi memecah masalah jadi unit bernama yang bisa dipakai ulang dan diuji sendiri; parameter = input eksplisit, return = output, hindari bergantung variabel global. Fungsi murni (tanpa efek samping) paling mudah diuji. Modularitas: kelompokkan fungsi terkait, sembunyikan detail di balik antarmuka kecil (total memanggil subtotal/discount/tax).

## Latihan
Berkas: main.py. Latihan dikerjakan lokal di folder ini saja — TANPA commit/push GitHub (instruksi run ini), jadi bagian "commit ke GitHub" pada teks latihan Space tidak dilakukan dan tidak diklaim dilakukan.

## Refleksi
- Berhasil: Pipeline subtotal->diskon->pajak->format lulus assert dan tiap fungsi diuji terpisah.
- Gagal / batas jujur: Pembulatan integer // harus disadari: pajak 11% dari 103500 = 11385 tepat, tapi nilai lain bisa terpotong; dicatat sebagai keputusan, bukan bug tersembunyi.
- Coba besok: Pisahkan jadi modul cart.py + main.py dan impor antarfile.

## Kuis
Pertanyaan Space: langkah paling efektif menguasai topik "Fungsi dan modularitas kode"?
Jawaban saya: opsi indeks 1 — "Menulis ulang contoh dengan tangan, mengubahnya, dan menjelaskan ulang dengan kata sendiri".
Alasan: persis pola 3 langkah di materi Space dan yang dilakukan latihan ini (tulis dari nol, ubah variabel/uji batas, jelaskan di catatan ini); membaca/menghafal/menonton tanpa praktik tidak membangun kemampuan memakai topiknya.
