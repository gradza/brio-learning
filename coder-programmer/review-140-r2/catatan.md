# 140 R2 — Optimasi biaya cloud
Produksi tidak dimatikan total karena trafik rendah bukan nol: pengguna malam/akhir pekan,
job latar, dan health check tetap butuh layanan; scale-down 0,5x di luar Sen-Jum 08-18.
Dev mati di luar Sen-Jum 09-17. Hitungan di main.py (biaya ~ jam x ukuran).
Indikator aman: CPU p95<80%, memori<85%, error rate<1%, latency p95 naik <20% (bukan CPU
rata-rata). Uji 3 hari kerja; rollback bila error>1% 15 menit / latency p95 naik >20% /
CPU p95>90%: kembalikan ukuran+jadwal semula. Pengaman: budget alert 50/80/100%, tag
pemilik, auto-hapus dev kedaluwarsa.
Kuis: CPU rata-rata 15% tapi p95 88% jam sibuk -> pertahankan kapasitas jam sibuk,
evaluasi scale-down/autoscaling di luar jam sibuk berdasar p95.
