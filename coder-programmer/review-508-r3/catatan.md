# Review 508 Ronde 3 — Optimasi Biaya Cloud (Triase +35%)

ReviewId: 379. Rencana satu halaman; hitungan dan guardrail di `main.py`.

- A API produksi $240, p95 CPU 35%/memori 40% stabil, SLA 99,9%:
  right-sizing turun satu tier bertahap, hemat perkiraan $60/bulan (asumsi
  tier lebih kecil 25% lebih murah). Guardrail: pantau p95 CPU/latensi/error;
  alarm CPU p95 > 70% selama 15 menit; validasi 10% trafik 24 jam; rollback
  ke tier lama bila alarm.
- B worker development $180, hanya Sen–Jum 09.00–17.00: penjadwalan mati di
  luar jam kerja, hemat $137,14/bulan (128/168 jam). Guardrail: kegagalan
  job pagi; rollback nyalakan 24/7 sementara.
- C database produksi $500, p95 CPU 78%, sensitif latensi: DIPERTAHANKAN,
  hemat $0. Mengecilkan di sini menukar penghematan kecil dengan risiko SLA.
- D snapshot lama $90, idle 90 hari, tanpa owner: hapus setelah verifikasi
  bukan satu-satunya backup dan arsip 7 hari, hemat $90/bulan.
Total perkiraan hemat $287,14/bulan.

## Tagging wajib
owner, environment, cost-center wajib semua resource; expiry wajib resource
sementara. Tag tidak lengkap: provisioning ditolak policy; resource lama tak
bertag dilaporkan mingguan ke cost-center, diberi tenggat 14 hari, lalu
dimatikan/dihapus setelah pemberitahuan bila tetap tanpa owner.

## Budget alert
70% → owner + cost-center: tinjau tren dan resource baru. 90% → on-call +
manajer tim: rencana triase 24 jam. 100% → eskalasi pimpinan + freeze
resource baru non-esensial sampai ada persetujuan.

## Kuis
Jawaban saya: opsi ke-3 — jangan downsizing permanen dari rata-rata;
pertahankan kapasitas puncak atau autoscaling/penjadwalan kapasitas,
validasi p95 + uji beban + alarm rollback. Alasan: p95 90% dua jam tiap
Senin adalah beban kritis SLA yang disembunyikan rata-rata 15%.
