# 564 React Komponen & Props
## Konsep
Komponen = fungsi data->tampilan, satu tanggung jawab. Props read-only, aliran satu arah dari induk; anak minta perubahan via callback. List di-map dengan key stabil unik = id data (bukan indeks) agar React mengenali elemen berubah/ditambah/dihapus. Props bertipe (TS) menangkap salah pakai di editor.
## Latihan & uji
`KartuProduk.tsx` komponen + Daftar 4 produk, label Habis saat stok 0, key=id. `main.py` mirror render-ke-string yang benar-benar diuji: 4 kartu, Habis, key, props frozen (ubah -> error).
## Refleksi
Pisahkan komponen tampilan murni dari pengambil data; jangan abstraksi sebelum kebutuhan kedua.
## Kuis
"Mengapa props tidak boleh diubah anak?" Jawaban: **agar aliran data satu arah dan perubahan mudah dilacak dari induk** (indeks 1).
## Catatan jujur
React/JSX tidak dijalankan (tidak ada toolchain React terpasang); .tsx adalah kode latihan, perilaku props/key diverifikasi lewat mirror Python.
