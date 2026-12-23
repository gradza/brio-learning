# Catatan PR (rencana bukti, belum dijalankan di GitHub)
- Dua job matrix Node 18 dan 20 harus muncul; kegagalan satu tidak membatalkan lain (fail-fast: false).
- Dua commit berurutan: run lama dibatalkan concurrency cancel-in-progress.
- Run kedua: cache hit karena key menyertakan hash package-lock.json.
- Artifact laporan-test-node-* dapat diunduh walau test gagal (if: always()).
Jujur: workflow hanya divalidasi lokal; PR/run GitHub nyata belum dilakukan.
