# Command Injection & LFI (id 27, Injeksi)

Input ke shell (; | && $()) = eksekusi perintah; input sebagai path (../) = baca file. Perbaikan: argv tanpa shell / library aman, allowlist pemetaan nilai, canonicalization + batasi direktori, least privilege.

Latihan: `main.py` (3 ronde assert, lab lokal/defensif, tanpa target eksternal).

Kuis pelajaran — jawaban saya: LFI membaca file melalui path, sedangkan command injection menjalankan perintah sistem operasi
