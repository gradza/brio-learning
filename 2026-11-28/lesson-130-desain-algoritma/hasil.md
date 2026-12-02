# L130 — Desain Algoritma & Optimasi

Hasil run nyata `python3 cari_duplikat.py` (1.000 angka acak, seed 42):
- loop bersarang: 0,0287 detik, 307 duplikat
- set: 0,000779 detik, 307 duplikat (hasil sama persis)
- set 37x lebih cepat.

## 2 kalimat
1. Cara set lebih cepat karena pencarian di set memakai hash sehingga
   rata-rata O(1), sedangkan loop bersarang membandingkan tiap pasangan
   sehingga O(n^2).
2. Untuk 1.000 angka, selisihnya sudah puluhan–ratusan kali lipat, dan
   selisih itu membesar secara kuadrat saat datanya bertambah.

## Kuis
Q: Mengapa pencarian di set biasanya lebih cepat daripada di list?
A: Set memakai hash sehingga pencarian rata-rata O(1). (opsi 1 — benar)
