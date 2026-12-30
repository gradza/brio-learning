# 567 Pembersihan Data Pandas
## Konsep
Data nyata berantakan (spasi, kapital, angka-teks, kosong, duplikat) dan analisis di atasnya salah dengan meyakinkan. Pola: strip+title teks, to_numeric(errors="coerce") -> gagal jadi NaN terlihat jelas, drop_duplicates. Nilai hilang: hapus/isi median/tandai "tidak diketahui" sesuai makna, dokumentasikan, simpan mentah, pembersihan via skrip yang bisa diulang.
## Latihan & uji
`main.py`: 10 baris berantakan (nama/kota/harga teks, 1 duplikat persis, harga kosong + bukan angka, kota kosong) -> bersih 6 baris, cetak sebelum-sesudah.
## Refleksi
Coerce membuat masalah terlihat; tanpa itu program berhenti atau diam-diam salah hitung.
## Kuis
'Fungsi errors="coerce"?' Jawaban: **mengubah nilai gagal konversi menjadi NaN** (indeks 1).
## Catatan jujur
Pandas asli terpasang dan dijalankan.
