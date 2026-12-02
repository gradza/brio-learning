# L75 Ronde 3 — latihan BARU: checklist deploy + HTTPS (Let's Encrypt) + zero-downtime

## Checklist sebelum deploy ke VPS
1. [ ] Kode di Git, tag versi (v1.0.0).
2. [ ] Variabel rahasia di .env (BUKAN di repo) — API key, DB password.
3. [ ] `npm ci` (bukan npm install) agar versi dependensi sama persis.
4. [ ] PM2 ecosystem.config.js + `pm2 save` + `pm2 startup`.
5. [ ] Nginx reverse proxy + `nginx -t` + reload.
6. [ ] Firewall: hanya 22 (SSH), 80, 443 terbuka.
7. [ ] HTTPS: certbot --nginx -d contoh.com (auto-renew).
8. [ ] Health check + log: `pm2 logs`, `journalctl`.

## Zero-downtime (garis besar)
- Jalankan versi baru di port lain (3001), uji health, lalu alihkan Nginx proxy_pass 3000->3001 dan reload Nginx.
- Rollback: alihkan kembali proxy_pass ke port lama.

## Simulasi di VM ini
- app.js jalan di 3000 (ronde 1); crash-app di-restart PM2-mini (ronde 2).
- HTTPS tidak diuji nyata (butuh domain + certbot); langkah certbot didokumentasi di atas.
