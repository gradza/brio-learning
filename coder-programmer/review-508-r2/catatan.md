# Review 508 Ronde 2 — Optimasi Biaya Cloud

ReviewId: 370. Budget USD 1.000, hari ke-18 sudah 80% (≈USD 800); proyeksi
tanpa aksi ≈USD 1.333/bulan. Rencana dan hitungan di `main.py` (assert).

## Tiga horizon (prioritas, hemat, dampak keandalan)
- 24 jam: hapus load balancer tanpa backend (USD 90, dampak nol); snapshot
  2 TB tak terpakai 180 hari — verifikasi dulu bukan satu-satunya backup,
  lalu hapus/arsip tier murah (USD 160, rendah bila terverifikasi); jadwalkan
  VM dev USD 180 hanya jam kerja ±40/168 jam (hemat USD 137,14, rendah) dan
  beri tag owner/environment saat itu juga.
- 1 minggu: jadwalkan DB staging USD 220 Senin–Jumat 09.00–17.00 (hemat
  USD 167,62, rendah); uji autoscaling/ukuran checkout di staging dengan
  beban puncak flash sale sebelum menyentuh produksi.
- Jangka panjang: tagging wajib, penegakan policy, alert bertingkat, review
  idle resource mingguan otomatis.
Total hemat teridentifikasi USD 554,76/bulan tanpa memperkecil checkout.

## Tagging wajib dan penegakan
Minimal owner, environment, cost-center; expiry wajib untuk resource
sementara. Penegakan: policy saat provisioning menolak resource tanpa tag,
laporan mingguan resource tak bertag ke owner cost-center, resource sementara
lewat expiry dimatikan setelah pemberitahuan. `validate_tags` di main.py
menguji aturan ini.

## Budget alert
50% → owner & cost-center (tinjau tren); 80% → on-call + owner (rencana aksi
24 jam); 100% → eskalasi manajer + freeze resource baru non-esensial.

## Right-sizing checkout: metrik dan rollback
VM checkout tidak boleh diperkecil hanya dari CPU rata-rata 15% karena puncak
flash sale 92% menentukan kapasitas; ukuran dari rata-rata akan jenuh tepat
saat pendapatan terbesar. Setelah perubahan bertahap pantau CPU puncak/p95,
latency p95, error rate, dan saturasi antrean. Rollback bila CPU p95 > 80%
selama 10 menit, latency p95 naik > 20% dari baseline, atau error rate naik
> 0,5 poin persen.

## Kuis
Jawaban saya: opsi ke-3 — analisis pola puncak/persentil, uji ukuran lebih
kecil atau autoscaling di staging, terapkan bertahap dengan monitoring dan
rencana rollback. Alasan: rata-rata 10% menyembunyikan puncak payroll 88%;
mematikan tanpa pemberitahuan dan menghapus tag bukan optimasi yang aman.
