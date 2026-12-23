# 141 R2 — MLOps drift
Adaptasi: validasi rentang manual setara aturan Pydantic (422 bukan 500), log JSON nyata di
main.py. Kelompok bergeser: rata-rata fitur jauh lebih tinggi dan prediksi positif 100%,
melewati ambang >20% / >15 poin -> alert terpicu. Ini indikasi drift input, bukan bukti
akurasi turun: tanpa label ground truth produksi kita tidak tahu prediksi benar/salah.
Tindakan: investigasi sumber data, pantau, siapkan label; jangan langsung latih ulang.
Kuis: 500 naik + latensi naik, distribusi fitur tetap -> masalah operasional, rollback ke v1
lalu investigasi deployment v2.
