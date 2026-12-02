# L77 Kuis Ronde 2 (baru)
Q1: Apa efek menaikkan threshold 64 -> 192?
A1: Makin sedikit piksel putih — hanya area paling terang yang lolos. Terverifikasi ronde2.py.
Q2: Bagaimana komputer "melihat" tepi objek?
A2: Dari perubahan nilai piksel yang tajam antar tetangga (gradien besar).
Q3: Mengapa threshold global bisa gagal?
A3: Bila pencahayaan tidak merata — area gelap yang terang relatif tetap jadi hitam.
