# Runbook: API lambat / error naik
## Gejala
- SLI ketersediaan < 99,9% dalam 1 jam, atau p95 latensi > 500 ms.
## 3 cek pertama
1. Dashboard: error 5xx per endpoint + deploy terakhir (kapan, siapa).
2. Dependensi: DB (koneksi, slow query) dan layanan hilir (timeout).
3. Sumber daya: CPU/memori instance, antrean, rate-limit.
## Rollback
- Rollback ke rilis sebelumnya bila error mulai <= 30 menit setelah deploy.
- Perintah: deploy rollback --to previous; verifikasi SLI 10 menit.
## Format status (tiap 30 menit)
- [WIB] Dampak: ... | SLI sekarang: ... | Hipotesis: ... | Tindakan: ... | ETA: ...
