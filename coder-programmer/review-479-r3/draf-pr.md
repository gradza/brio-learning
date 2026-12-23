# PR: Paginasi halaman 1 mulai dari item pertama

Masalah: halaman(data, 1, 10) melewatkan 10 item pertama.
Akar penyebab: offset dihitung nomor*ukuran, seharusnya (nomor-1)*ukuran.
Perubahan: satu baris di paginasi.py + test reproduksi + .gitignore.
Bukti: sebelum perbaikan test gagal; sesudah perbaikan test lulus.
Risiko/batasan: nomor halaman <=0 belum divalidasi (issue terpisah).
