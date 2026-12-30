# Review 509 Ronde 2 — MLOps Dasar (Rollback Otomatis)

ReviewId: 374. `main.py` menjalankan v2 agresif (ambang 0,35) vs v1 stabil
(0,50) atas 6 batch deterministik: 2 normal, 1 anomali sesaat, 3 degradasi.
Aturan: rollback v2→v1 hanya bila error rate > 0,40 selama 2 batch
berturut-turut. Tabel metrik tercetak saat run; log keputusan JSON
(`rollback_log.json`) berisi timestamp, versi sebelum/sesudah, metrik
pemicu, dan alasan tiap batch.

Bukti dari assert: batch anomali tidak memicu rollback, batch degradasi
pertama belum rollback, batch degradasi kedua memicu rollback ke v1.

Trade-off ambang: terlalu sensitif (mis. rollback pada 1 batch) menyebabkan
flapping dan membuang model yang sebenarnya sehat karena noise sesaat;
terlalu lambat (ambang tinggi/banyak batch) membiarkan pengguna menerima
prediksi buruk lebih lama. Aturan 2 batch berturut-turut adalah kompromi:
menyaring lonjakan tunggal sambil tetap bereaksi dalam dua jendela pada
degradasi nyata. Di produksi tambahkan syarat volume minimum per batch dan
jeda sebelum v2 boleh dicoba lagi.

## Kuis
Jawaban saya: opsi ke-3 — pertahankan rilis terbatas sambil memantau
beberapa jendela berikutnya, rollback bila degradasi melewati ambang secara
persisten. Alasan: satu lonjakan 5 menit yang pulih dengan drift rendah
belum membuktikan model rusak; mengabaikan metrik atau melatih ulang di
production dari data 5 menit sama-sama ceroboh.
