# Analisis (angka persis: output main.py)
Akurasi menipu karena kelas mayoritas 95%: dummy yang selalu menjawab
"negatif" meraih akurasi ~0,95 sambil recall dan F1 kelas minoritasnya 0 —
ia tidak pernah menemukan satu pun kasus positif. Logistik biasa cenderung
ikut bermain aman demi akurasi sehingga recall minoritas rendah. Dengan
class_weight balanced, kesalahan pada kelas minoritas dihukum jauh lebih
berat, ambang efektif bergeser, recall naik tajam dan F1 membaik, dengan
trade-off precision turun (lebih banyak alarm palsu) dan akurasi total turun.
Jadi balanced benar-benar membantu bila melewatkan positif lebih mahal
daripada alarm palsu, dan tidak membantu bila precision yang utama. Model
dipilih dari validasi berdasarkan F1/recall lalu diuji SEKALI di data uji;
scaler hanya di-fit dari data latih agar statistik validasi/uji tidak bocor.
Bukti generalisasi: F1/recall uji model terpilih tetap jauh di atas dummy
(recall dummy 0) dengan pola yang mirip validasi, bukan hanya bagus di latih.
Pengganti jujur: sklearn tidak tersedia, dataset/logistik dibuat manual
dengan parameter setara (2000, 10 fitur, 5 informatif, 95/5, flip 2%).
