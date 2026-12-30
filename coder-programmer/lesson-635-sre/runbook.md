# Runbook insiden: API 5xx melonjak
1. Mitigasi dulu: rollback rilis terakhir / matikan fitur via flag / alihkan trafik.
2. Komunikasi: status page + kanal insiden, update tiap 15 menit.
3. Stabilkan: pantau error rate, latensi p95, saturasi.
4. Sesudah pulih: postmortem tanpa menyalahkan, garis waktu, akar masalah, tindak lanjut berbatas waktu.
