# 580 — Routing dan Data Fetching di React Tanpa Race Condition
Track: Web Frontend | 26 Des 2026

## Konsep (kata sendiri)
Routing membuat satu aplikasi terasa banyak halaman; parameter URL (/produk/42) adalah sumber kebenaran data yang diambil. Pindah cepat 42->43 bisa membuat respons lama selesai belakangan dan menimpa data baru (race condition). Fetching sehat menangani loading/error/sukses, dan AbortController membatalkan fetch lama saat parameter berubah/komponen dilepas sehingga hasilnya diabaikan.

## Latihan & uji
main.py: pencocok rute daftar/detail/tidak-ditemukan, layar detail dengan tiga status, skenario pindah cepat (respons 42 datang setelah 43 -> diabaikan, data tetap Tas), dan error produk 99. Assert lulus.

## Kuis
Q: Fungsi utama AbortController pada fetching?
A: Membatalkan permintaan lama agar hasilnya tidak menimpa data baru. Alasan: permintaan yang sudah tidak relevan tidak boleh menulis state.

## Refleksi
Race condition paling jelas saat urutan selesai dibalik sengaja dalam uji — tanpa abort, data salah tampil diam-diam.

## Catatan jujur
SIMULASI Python stdlib: tidak ada React Router/API publik sungguhan; API adalah dict lokal dan AbortController dimodelkan token batal. Lokal, tanpa commit GitHub.
