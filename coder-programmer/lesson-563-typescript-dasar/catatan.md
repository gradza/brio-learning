# 563 TypeScript Dasar
## Konsep
JS dinamis: salah tipe baru ketahuan runtime. TS menambah anotasi, interface (bentuk objek), union type (pilihan terbatas); editor/compiler menangkap salah tipe sebelum jalan. Hindari `any`. Tipe dihapus saat compile, jadi data API/input tetap butuh validasi runtime.
## Latihan & uji
`main.ts`: interface Produk + labelStok -> Habis/Menipis/Tersedia, diuji 3 produk. Kesalahan tipe sengaja (harga string) ditulis sebagai komentar beserta pesan error yang diharapkan, lalu versi benar yang jalan.
## Refleksi
Beri tipe di batas penting (props, respons API), adopsi strict bertahap.
## Kuis
"Manfaat utama TypeScript?" Jawaban: **menangkap kesalahan tipe sebelum program dijalankan** (indeks 0). Bukan mempercepat halaman, bukan validasi runtime otomatis.
## Catatan jujur
`tsc` TIDAK terpasang di mesin ini; file dijalankan Node 24 type-stripping (menghapus anotasi, TIDAK memeriksa tipe). Jadi pemeriksaan tipe statisnya tidak benar-benar dieksekusi di sini — pesan error tsc di komentar adalah yang diharapkan, bukan output terverifikasi lokal.
