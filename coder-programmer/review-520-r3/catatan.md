# 520 r3 (reviewId 394) — Pipeline JSONL pemulihan crash

Desain: kunci alami `order_id`, upsert (update tanpa baris baru), duplikat identik dilewati, baris rusak (total negatif, order_id kosong, JSON invalid) dikarantina + alasan, staging di memori lalu commit; checkpoint hanya maju **setelah** commit berhasil.
Urutan bukti di main.py: (1) run crash tengah Load sebelum checkpoint → tak ada commit, checkpoint tetap 0, target kosong; (2) run normal pemulihan → baru 3, diperbarui 1 (A1 pending→shipped), dilewati 1 (duplikat identik), karantina 3; (3) run normal lagi input sama (replay penuh) → baris akhir tetap 3, total nilai 175.000, hash SHA-256 output identik dengan run normal sebelumnya (idempoten).
Rekonsiliasi run pemulihan: baru/diperbarui/dilewati/karantina = 3/1/1/3, cocok dengan 8 baris input.

## Kuis
Checkpoint disimpan **sebelum** commit lalu crash — benar **idx1: batch terlewat karena checkpoint sudah maju, data hilang**.
Alasan: saat restart pipeline percaya checkpoint dan melanjutkan sesudah batch yang sebenarnya belum ter-commit, sehingga batch itu tak pernah diproses ulang; urutan aman adalah commit dulu, baru checkpoint (atau keduanya atomik), dan upsert idempoten menoleransi pemrosesan ulang bila crash di antara keduanya.
