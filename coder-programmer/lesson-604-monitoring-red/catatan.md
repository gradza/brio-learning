# Catatan 604 — Monitoring dan Alerting: Dari Metrik ke Tindakan

Layanan contoh: API pembayaran.
Tiga metrik RED:
- Rate: request/detik yang diterima (lalu lintas; turun drastis juga gejala).
- Errors: rasio request gagal 5xx terhadap total (yang dirasakan pengguna).
- Duration: latensi p95 dalam detik (ekor lambat, bukan rata-rata yang menipu).

Alert berbasis gejala:
- Kondisi: error-rate > 5% selama 3 menit berturut-turut (ambang + durasi).
- Keparahan: page on-call (pengguna benar-benar gagal membayar).
- Bukan alert: CPU 90% sesaat — itu penyebab potensial, bukan gejala; cukup
  dashboard/tiket, jangan membangunkan orang (kelelahan alert).

Runbook 3 langkah pertama saat alert berbunyi:
1. Konfirmasi dampak: cek dashboard RED + contoh error terbaru; berapa
   pengguna terdampak, sejak kapan, apakah berkorelasi dengan deploy terakhir.
2. Mitigasi tercepat: bila korelasi deploy jelas, rollback; bila dependensi
   (gateway pembayaran) yang tumbang, aktifkan mode antre/retry dan banner status.
3. Komunikasi + catat: umumkan di kanal insiden (dampak, mitigasi, ETA update
   berikutnya), lalu tulis kronologi untuk post-mortem.

`main.py` membuktikan: lonjakan error 20% selama 1 menit TIDAK menyalakan
alert; error >5% bertahan menyalakan alert mulai menit ke-3 pelanggaran;
tepat di ambang tidak menyala.

## Kuis
"Alert yang baik terutama harus..."
Jawaban: idx1 — "Dapat ditindaklanjuti dan terkait gejala yang dirasakan pengguna".
Alasan: alert yang berbunyi untuk setiap lonjakan CPU sesaat melatih tim
mengabaikannya; alert gejala (error/latensi yang dialami pengguna) dengan
ambang+durasi dan runbook membuat setiap bunyi berarti tindakan nyata.
