# L139 — Runbook: API Down (1 halaman)

## 5 perintah pengecekan (berurutan)
1. `curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/health`
   — apakah API merespons sama sekali?
2. `ps aux | grep api` — apakah proses API masih hidup?
3. `tail -50 api.log` — error terakhir apa? (OOM? crash? deploy gagal?)
4. `df -h; free -m` — disk / memori penuh?
5. `curl -s http://localhost:8000/health` dari mesin lain — jaringan
   atau hanya proses lokal?

## Kapan rollback
- Deploy terakhir < 30 menit lalu DAN error mulai tepat setelah deploy
  -> rollback ke versi sebelumnya, jangan debug di produksi.
- Error 5xx > 50% selama 5 menit berturut-turut -> rollback / failover.

## Siapa dihubungi
1. On-call backend (pertama), 2. pemilik layanan, 3. tim infra bila
   host / jaringan yang bermasalah.

## Template pesan status
"Kami sedang mengalami gangguan pada [layanan] sejak [jam WIB].
Tim sedang melakukan [mitigasi]. Update berikutnya [jam]."

## Simulasi (dilakukan)
Matikan API latihan 5 menit -> ikuti runbook -> pulih. Lihat simulasi.md.
