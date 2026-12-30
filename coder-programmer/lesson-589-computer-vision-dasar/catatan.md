# 589 — Computer Vision Dasar: Gambar sebagai Angka
Track: AI & Machine Learning | 26 Des 2026

## Konsep (kata sendiri)
Bagi komputer gambar adalah susunan angka: berwarna = 3 kanal RGB per piksel, grayscale = 1 nilai kecerahan 0 (hitam) sampai 255 (putih); 640x480 berarti 307.200 piksel. Threshold mengubah piksel di atas nilai tertentu jadi putih, sisanya hitam (memisahkan objek dari latar). Kernel kecil yang digeser ke seluruh gambar (konvolusi) bisa mengaburkan atau menonjolkan tepi — Sobel mengukur perubahan kecerahan horizontal+vertikal.

## Latihan & uji
main.py memproses tiga gambar menjadi grayscale, biner, dan tepi Sobel, lalu membandingkan piksel tepi kuat: papan catur terkuat, lalu kotak, gradasi terlemah. Dugaan penyebab: tepi jelas lahir dari kontras tajam antar-piksel bertetangga; gradasi berubah perlahan sehingga gradiennya kecil. Assert lulus, termasuk merah murni -> grayscale 76.

## Kuis
Q: Pada grayscale 8-bit, nilai 0 dan 255 umumnya berarti...
A: Hitam dan putih. Alasan: 8 bit memberi 256 tingkat kecerahan dari gelap penuh ke terang penuh.

## Refleksi
Semua operasi vision tingkat lanjut berdiri di atas aritmetika piksel sederhana ini. Temuan saat uji: papan catur 1 piksel merah/biru menghasilkan tepi Sobel nol — gradien tetangga saling meniadakan dan kedua warna grayscale-nya berdekatan; blok catur 4px hitam/putih baru memberi tepi terkuat. Skala pola vs ukuran kernel itu penting.

## Catatan jujur
Gambar SINTETIS buatan kode (kotak/gradasi/catur), bukan tiga foto sungguhan — tidak ada foto/PIL di latihan ini; Python stdlib murni. Lokal, tanpa commit GitHub.
