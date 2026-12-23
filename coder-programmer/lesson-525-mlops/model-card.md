# Model Card — Deteksi Transaksi Anomali v1.3.0

- **Tanggal rilis:** 2026-12-20 (versi sebelumnya v1.2.0, 2026-12-10)
- **Data latih:** transaksi-2026-09..12-15, 1,45 jt baris, snapshot
  `dvc:b207`; label dari hasil investigasi manual, bukan aturan lama.
- **Parameter:** `lr=0.03, max_depth=7, n_estimators=600` (gradient boosting).
- **Metrik validasi:** AUC 0,927; F1 0,861 (v1.2.0: AUC 0,913; F1 0,842).
- **Pemantauan:** drift rata-rata fitur `nilai_transaksi_rb` dicek harian
  terhadap baseline latih; pergeseran relatif > 10% memicu peringatan
  (lihat `main.py`). Musim liburan pernah menggeser > 20% pada simulasi —
  jadwalkan latih ulang sebelum periode promosi besar.
- **Batasan:** tidak dilatih pada transaksi mata uang asing; skor bukan
  keputusan final, analis manusia yang memutuskan blokir.
- **Rollback:** v1.2.0 tetap terdaftar; alihkan trafik kembali bila AUC
  produksi (label tertunda 7 hari) turun di bawah 0,90.
