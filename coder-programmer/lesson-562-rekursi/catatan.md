# 562 Rekursi
## Konsep
Rekursi = base case (berhenti, jawaban langsung) + langkah rekursif yang mengecilkan masalah menuju base case. Panggilan belum selesai menumpuk di call stack, hasil kembali dari atas. Cocok untuk pohon/bersarang; linear sederhana lebih hemat dengan loop; terlalu dalam -> stack overflow.
## Latihan & uji
`main.js`: hitungFile folder 3 tingkat (=4) dengan log berindentasi kedalaman, totalNilai bersarang (=15), array kosong (=0).
## Refleksi
Debug rekursi: cetak indentasi kedalaman, periksa tiap panggilan benar-benar mengecil.
## Kuis
"Akibat rekursi tanpa base case tercapai?" Jawaban: **panggilan menumpuk hingga stack overflow** (indeks 2).
## Catatan jujur
Node asli.
