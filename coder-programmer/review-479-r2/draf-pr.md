# PR: Bagi nol melempar ValueError yang jelas

Issue: bagi(1, 0) melempar ZeroDivisionError mentah; pemanggil tidak tahu
apakah ini bug internal atau input tidak valid.
Perubahan: cek pembagi nol di kalkulator.py + test reproduksi + .gitignore (3 file).
Bukti pengujian: sebelum perbaikan test gagal ZeroDivisionError;
sesudah perbaikan test lulus.
Risiko/batasan: pemanggil lama yang menangkap ZeroDivisionError perlu
menyesuaikan ke ValueError.
