# L141 — MLOps: Deploy & Monitoring

- Model: k-NN (k=3), 2 fitur, dilatih di train.py, disimpan model.pkl
  (pickle — pengganti joblib karena sklearn tidak tersedia di mesin ini).
- API: api.py, endpoint POST /predict, 5 data uji: 5/5 benar.
- Rencana monitoring:
  - Metrik: akurasi pada data berlabel yang masuk, distribusi fitur
    (rata-rata petal_length/width), latensi p95, error rate.
  - Model dianggap menurun: akurasi < 90% selama 3 hari berturut-turut
    atau rata-rata fitur bergeser > 20% dari training (data drift).
  - Latih ulang: bila drift terdeteksi + ada 200+ sampel baru berlabel;
    simpan versi model (model-v2.pkl) dan bandingkan sebelum ganti.

## Kuis
Q: Apa yang dimaksud dengan data drift dalam MLOps?
A: Pola data di produksi berubah dari data training sehingga akurasi
   model bisa menurun. (opsi 1 — benar)
