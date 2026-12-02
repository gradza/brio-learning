# L47 Review 3 — Refactoring bertahap hitung_biaya_kirim (3 percabangan bersarang
# + angka ajaib). 4 characterization test ditulis DULU (2 normal, 1 edge/batas,
# 1 error) sebagai baseline hijau. Refactoring 4 langkah sangat kecil (ekstrak
# validasi -> konstanta bernama -> ekstrak tarif_berat/tarif_jarak -> pisah
# penyesuaian layanan), test dijalankan setelah SETIAP langkah, hasil IDENTIK di
# semua langkah; checkpoint tiap langkah di r3_checkpoint/.
# Refleksi: perilaku yang dipertahankan = seluruh tarif bertingkat + urutan
# penyesuaian (ekspres dulu, lalu diskon member); paling mudah dibaca =
# hitung_biaya_kirim() tinggal 3 baris; code smell tersisa = tarif_berat dan
# tarif_jarak menduplikasi pola bertingkat yang sama (bisa digeneralisasi), dan
# diskon member sebaiknya pindah ke modul harga.
# Kuis Review 3: test merah setelah memindah validasi -> kembalikan perubahan
# terakhir, periksa perbedaan perilaku, ulangi dengan langkah lebih kecil
# (jawaban benar).
