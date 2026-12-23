# Review 136 ronde 3 — ETL dua cabang
Karantina lebih baik daripada hapus: baris buruk bisa diaudit/diperbaiki sumbernya, tak hilang diam-diam. Dedup id simpan kemunculan terakhir; load mengganti hasil lama (bukan append) agar rerun tak menggandakan.
Kuis: pendapatan dobel setelah rerun = load append tanpa cek id; buat load idempoten (dedup/upsert/ganti hasil lama).
