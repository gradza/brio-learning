# Penjelasan
w positif karena gradien mendorong bobot searah hubungan x->y: contoh x besar
berlabel 1 dan x kecil berlabel 0, jadi menaikkan w menurunkan loss. b mendekati
0 karena data simetris di sekitar x=0 (pasangan -2/-1 vs 1/2, label seimbang),
sehingga titik potong optimal ada di x=0. Gradien (dz=p-y) menunjukkan arah dan
besar kesalahan tiap contoh; learning rate menentukan ukuran langkah mengikuti
gradien itu — terlalu kecil lambat, terlalu besar melompati minimum.
p=0,95 BUKAN berarti pasti siap: itu estimasi probabilitas model dari pola data
latih kecil ini, bukan kepastian; sekitar 5 dari 100 kasus serupa bisa berbeda.
