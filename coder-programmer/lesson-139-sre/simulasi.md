# L139 — Simulasi Incident (API down 5 menit -> pulih)

Langkah yang dijalankan (skrip shell, dicatat di sini):
1. Jalankan `api_latihan.py` di background -> `curl /health` = 200 OK.
2. Matikan prosesnya (kill) -> `curl /health` gagal (connection refused)
   = API down terdeteksi pada cek runbook #1 dan #2.
3. `tail` log: tidak ada error aplikasi — proses memang dimatikan
   (simulasi crash), bukan deploy gagal -> kriteria rollback tidak
   terpenuhi (bukan deploy terakhir), jadi: restart proses, bukan rollback.
4. Nyalakan ulang -> `curl /health` = 200 OK, layanan pulih.

Waktu down simulasi dipersingkat dari 5 menit menjadi hitungan detik
agar latihan selesai dalam sesi ini; urutan runbook diikuti penuh.

## Kuis
Q: Apa langkah pertama yang benar saat layanan sedang down?
A: Memitigasi dampak dan memulihkan layanan, misalnya dengan rollback.
   (opsi 1 — benar)

## Hasil run terverifikasi (run_simulasi.py)
- health sebelum mati: 200
- health saat mati: 0 (connection refused — API down)
- health sesudah restart: 200, server dimatikan bersih sesudahnya.
