# Lesson 600 — Automasi Tugas dengan Python: Aman dengan Dry-Run

Track: Python & Data. Latihan: folder uji 10 berkas dummy ekstensi
campuran, skrip pengelompokan mode dry-run, periksa rencana, baru
pemindahan sungguhan, dan pastikan run ulang tidak mengubah apa pun.

## Yang dikerjakan (`main.py`, stdlib-only, `pathlib`)

Program membuat `kerja/folder-uji/` berisi 10 dummy (3 txt, 2 jpg, 2 pdf,
1 csv, 1 md, 1 png; subfolder `kerja/` dibersihkan tiap run agar
demonstrasi deterministik). `kelompokkan(folder, dry_run=True)` hanya
mencetak rencana pindahan per ekstensi; `dry_run=False` benar-benar
memindahkan ke subfolder bernama ekstensinya.

Assert nyata: dry-run merencanakan 10 pindahan tetapi daftar berkas
akar tidak berubah dan belum ada subfolder; sesudah apply akar kosong
dan isi tiap kelompok persis seperti diharapkan; run ulang menghasilkan
0 pindahan (idempotent — berkas yang sudah di subfolder tidak disentuh).
`python3 main.py` → PASS.

## Kuis

"Fungsi utama mode dry-run pada skrip automasi adalah..." Pilihan:
0 lebih cepat, 1 menampilkan rencana tindakan tanpa benar-benar mengubah
data, 2 menghapus berkas lama otomatis, 3 jalan tanpa Python.

**Jawaban: indeks 1 — menampilkan rencana tindakan tanpa benar-benar
mengubah data.** Rencana bisa ditinjau/disetujui dulu sehingga kesalahan
logika (salah folder, salah pola nama) ketahuan sebelum data sungguhan
rusak; digabung idempotensi, skrip aman dijalankan berulang.
