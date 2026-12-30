# 568 Visualisasi Data
## Konsep
Mulai dari pertanyaan: batang untuk banding kategori, garis untuk tren waktu, scatter hubungan dua numerik, lingkaran hanya sedikit bagian utuh. Label wajib: judul isi, sumbu+satuan, periode/sumber. Urutkan batang bila urutan tak bermakna; warna untuk sorot satu hal. Jujur: sumbu batang mulai nol, jangan potong pencilan diam-diam. Uji 5 detik: orang lain bisa sebut kesimpulan utama?
## Latihan & uji
`main.py`: penjualan 7 hari grafik garis berjudul+label satuan, disimpan `penjualan.png`; assert tertinggi Sabtu 240, terendah Selasa 95 (ribu rupiah).
## Refleksi
Jenis grafik mengikuti pertanyaan, bukan favorit.
## Kuis
"Grafik tren penjualan harian sebulan?" Jawaban: **grafik garis** (indeks 0).
## Catatan jujur
Matplotlib asli, backend Agg (tanpa layar) -> PNG, bukan plt.show() interaktif.
