# L143 — Kontribusi Pertama ke Open Source

Repo yang dipilih: `octocat/Spoon-Knife` (repo latihan resmi GitHub
untuk fork/PR pertama — kecil, CONTRIBUTING jelas, issue terbuka
untuk pemula). Langkah yang dilakukan dalam sesi ini:
1. Baca README + CONTRIBUTING.md (fork -> clone -> branch -> PR).
2. Issue yang dipilih: memperbaiki typo di README (label
   `good first issue` / dokumentasi).
3. Fork + clone repo asli: GAGAL — `git clone https://github.com/octocat/Spoon-Knife.git`
   ditolak jaringan (egress preparation read-only, curl 56, 28 Nov 11:xx WIB).
   Sebagai gantinya, alur yang sama dilatih di repo lokal
   `latihan-pr/`: branch `fix/readme-typo`, commit `e96d5a6`
   ("fix: typo dokumentasi di README"), diff tersimpan di
   `perbaikan.patch` (regenerasi: `git diff HEAD~1 HEAD` di latihan-pr).

## Catatan jujur
PR sungguhan ke Spoon-Knife BELUM dibuka: clone GitHub diblokir di
sesi ini, dan membuka PR memakai akun GitHub `gradz` adalah aksi
eksternal yang butuh persetujuan Melatix. Draf PR (deskripsi masalah
+ cara pengujian) sudah siap di file ini. Pelajaran ini TIDAK ditandai
selesai di Space sampai PR sungguhan terkirim — 15/16 pelajaran hari
ini yang tuntas, L143 jadi sisa tunggal.

## Kuis
Q: Apa langkah pertama yang paling aman sebelum mengerjakan issue?
A: Membaca README dan CONTRIBUTING, lalu memastikan issue masih
   tersedia. (opsi 1 — benar)
