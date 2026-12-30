# 518 r3 (reviewId 399) — Audit skalabilitas 1 → 8 instance

| Masalah | Dampak 8 instance | Perbaikan |
|---|---|---|
| Uploads di disk lokal | File hanya ada di instance penerima; request berikutnya ke instance lain = 404, hilang saat instance mati | Object storage bersama (S3/sejenis) + URL/CDN, disk lokal hanya cache sementara |
| Cron 5 menit di dalam app | Job jalan 8× bersamaan: email/tagihan dobel, race condition | Scheduler tunggal/leader election, atau job queue + idempotency key + lock terdistribusi |
| Cache harga di memori per instance | Harga beda antar instance, user lihat harga berubah-ubah tergantung LB | Cache bersama (Redis) dengan TTL/invalidasi, atau terima staleness terukur & konsisten |
| Pool 30/instance, DB sanggup 120 | 8×30=240 koneksi > 120: DB menolak koneksi, antrean & timeout massal | Pool maks aman: cadangan 24 → (120−24)/8 = **12/instance** (tanpa cadangan 15); pertimbangkan PgBouncer |
| `/health` selalu 200 walau DB putus | LB tetap kirim trafik ke instance tak bisa layani → error user padahal instance sehat lain ada | Pisah liveness (proses hidup) vs readiness (DB/dependensi ok); readiness gagal = keluar rotasi, bukan restart membabi buta |

Hitungan: total 8×30=240; aman 12/instance dengan cadangan 24 (admin/migrasi/monitoring).
Rollout bertahap: 1 instance → sebagian kecil trafik → naik bertahap sambil pantau error rate, p95 latency, CPU, koneksi DB aktif/antre.
Kriteria halt/rollback: error rate naik di atas baseline, p95 memburuk signifikan, koneksi DB mendekati 120, atau readiness flapping — hentikan kenaikan, kembalikan trafik ke versi/instance lama.

## Kuis
1 dari 4 instance lambat tetap terima 25% trafik round-robin hingga timeout — benar **idx2: health check keluarkan yang tak sehat + least-connections**.
Alasan: RR buta membagi rata tanpa peduli beban/kesehatan (1/4 = 25% kena); readiness mengeluarkan instance sakit dari rotasi dan least-connections mengarahkan ke yang paling sedikit koneksi aktifnya.
