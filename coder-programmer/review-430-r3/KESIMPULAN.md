# Kesimpulan
lr 0,5 turun paling stabil: loss menyusut konsisten dan klasifikasi benar
(lihat output main.py). lr 0,01 terlalu kecil: langkah mengikuti gradien
sangat pendek sehingga 100 epoch belum cukup memisahkan kelas. lr 5,0 jauh
lebih agresif: loss turun cepat di data kecil ini, tetapi langkah sebesar
itu berisiko melompati minimum dan berosilasi pada data lain. Arah update
masuk akal: dz = p - y positif saat prediksi terlalu tinggi untuk target 0,
sehingga bobot input positif dikurangi; sebaliknya target 1 yang
diprediksi rendah menaikkan bobot. Karena jam belajar dan latihan soal
yang besar berlabel lulus, w1 dan w2 berakhir positif.
