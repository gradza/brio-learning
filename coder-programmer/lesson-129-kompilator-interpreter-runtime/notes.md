# L129 — Kompilator, Interpreter, dan Runtime

## Jalankan (berhasil)
`python3 halo.py` -> `Halo, saya Brio, umur 1 tahun.` + 2 baris info.

## Error yang disengaja
Ubah `nama` di baris terakhir menjadi `nana` (variabel tidak ada),
lalu jalankan lagi. Pesan error lengkap:
`NameError: name 'nana' is not defined` (baris terakhir halo.py).

## 3 kalimat
1. Error ini terjadi di tahap runtime (interpreter), bukan compile —
   Python mengeksekusi baris demi baris dan baru gagal saat mencapai
   baris yang memakai nama yang tidak didefinisikan.
2. Penyebabnya adalah baris terakhir yang merujuk `nana`, nama variabel
   yang tidak pernah didefinisikan di file ini.
3. Perbaikannya: kembalikan nama variabel ke `nama` yang didefinisikan
   di baris pertama, lalu jalankan ulang sampai tidak ada NameError.

## Kuis
Q: Apa peran utama sebuah kompiler?
A: Menerjemahkan seluruh kode sumber menjadi kode mesin sebelum program
   dijalankan. (opsi 1 — benar)
