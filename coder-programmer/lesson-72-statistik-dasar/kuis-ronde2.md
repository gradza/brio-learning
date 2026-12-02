# L72 Kuis Ronde 2 (baru)
Q1: Apa itu persentil p95 waktu muat?
A1: 95% pengukuran di bawah nilai itu; p95 dipakai untuk SLA performa. Terverifikasi ronde2.py.
Q2: Bagaimana aturan IQR mendeteksi outlier?
A2: Nilai > Q3 + 1.5*IQR (atau < Q1 - 1.5*IQR) dianggap outlier. 15.0 terdeteksi, lainnya tidak.
Q3: Mengapa p50 sama dengan median?
A3: Keduanya nilai tengah (50% data di bawahnya). Terverifikasi: p50 == median persis.
