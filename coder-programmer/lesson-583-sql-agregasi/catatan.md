# 583 — SQL untuk Analisis Data: Agregasi dan Pengelompokan
Track: Python & Data | 26 Des 2026

## Konsep (kata sendiri)
Agregat (COUNT/SUM/AVG/MIN/MAX) merangkum banyak baris jadi satu nilai; GROUP BY membagi baris ke kelompok (per kategori) lalu agregat dihitung per kelompok. WHERE menyaring baris SEBELUM pengelompokan (status='selesai' membuang transaksi batal), HAVING menyaring kelompok SETELAH agregasi (SUM(total)>1.000.000). Urutan berpikir: FROM -> WHERE -> GROUP BY -> HAVING -> SELECT -> ORDER BY.

## Latihan & uji
main.py sqlite3 in-memory: 15 transaksi selesai + 1 batal besar sebagai jebakan. Tiga query latihan: omzet per kategori (elektronik 4.000.000, batal tidak ikut), pelanggan terbesar (ani 2.230.000), kategori transaksi >2 (keempatnya), plus HAVING omzet >1 juta (hanya elektronik). Assert lulus.

## Kuis
Q: Kapan HAVING digunakan dibanding WHERE?
A: Untuk menyaring hasil agregasi setelah GROUP BY. Alasan: WHERE tidak bisa memakai SUM/COUNT karena baris belum dikelompokkan.

## Refleksi
Baris batal 9.999.999 membuktikan WHERE vs HAVING bukan teori: salah tempat, angka bisnis langsung bohong.

## Catatan jujur
SQLite stdlib sungguhan (bukan simulasi), data contoh buatan sendiri. Lokal, tanpa commit GitHub.
