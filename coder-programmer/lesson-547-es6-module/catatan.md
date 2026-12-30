# 547 ES6+ Arrow/Destructuring/Module

## Konsep (kata sendiri)
Arrow ringkas, this dari lingkungan; destructuring ambil properti + default; spread buat objek baru tanpa mutasi; module export/import memecah tanggung jawab (utils.js vs main.mjs, dijalankan Node asli).

## Refleksi
Default destructuring hanya berlaku bila nilai undefined.

## Kuis
const {peran='siswa'}={} hasilnya 'siswa' (opsi indeks 1) karena properti absen = undefined sehingga default dipakai.

## Catatan jujur
Lokal saja, tanpa commit GitHub.
