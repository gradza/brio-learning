# Review 509 Ronde 3 — MLOps Dasar (Registry & Rollback)

ReviewId: 381. `main.py` menulis registry.json (v1/v2, versi data latih,
metrik validasi, status) dan audit_log.json. Dua indikator per batch:
rata-rata fitur utama dan error rate vs baseline v1 (0,50 / 0,05). Aturan:
rollback otomatis ke v1 bila error > 0,20 pada 2 batch berturut-turut,
dengan waktu, metrik pemicu, dan alasan di audit log. Skenario normal tidak
memicu rollback; skenario bergeser (mean_feature 0,78→0,81, error
0,31→0,34) memicu rollback pada batch ketiga. Keduanya di-assert.

Keputusan (4 kalimat): Rollback segera dibenarkan bila error produksi naik
persisten melewati ambang sementara v1 tetap stabil, karena pengguna sedang
dirugikan sekarang dan v1 adalah jalan keluar yang terbukti. Retraining
adalah kebutuhan berikutnya bila penyebabnya drift data yang menetap, bukan
pengganti rollback, dan hanya setelah label serta kualitas data baru
diverifikasi. v2 boleh dideploy ulang bila akar penyebab teridentifikasi,
model hasil perbaikan mengalahkan v1 pada data produksi terakhir yang
terlabel, dan canary kecil lulus ambang yang sama selama beberapa jendela.
Tanpa bukti itu, menaikkan v2 hanya mengulang insiden.

## Kuis
Jawaban saya: opsi ke-2 — hentikan canary, kembalikan trafik ke v1 sambil
investigasi perbedaan produksi. Alasan: validasi offline tidak mengalahkan
bukti produksi; menghapus log menyembunyikan masalah dan retraining buta
dengan data tak terverifikasi berisiko memperparah.
