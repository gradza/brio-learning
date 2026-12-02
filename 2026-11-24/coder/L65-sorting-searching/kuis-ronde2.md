# L65 Kuis Ronde 2 (baru)
Q1: Berapa perbandingan maksimum binary search pada 20 elemen?
A1: 5 (ceil(log2 20)=5). Terverifikasi di ronde2.py: pencarian 101 memakai <=5 banding.
Q2: Apa yang dikembalikan bila target tidak ada?
A2: -1 (kedua fungsi). Terverifikasi: target 101 dan 0 -> -1.
Q3: Kapan linear search lebih baik dari binary search?
A3: Bila data kecil/tidak terurut dan biaya mengurutkan lebih besar dari sekali pencarian linear.
