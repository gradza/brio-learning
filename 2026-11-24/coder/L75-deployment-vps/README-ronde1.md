# L75 Ronde 1 — Deploy Node.js Hello World (simulasi VPS lokal)

## Langkah yang dilakukan (setara VPS)
1. `node app.js` (port 3000) — aplikasi jalan; di VPS: `pm2 start ecosystem.config.js`.
2. `curl http://localhost:3000` — verifikasi respons Hello World.
3. Nginx reverse proxy: file `nginx.conf` ditulis (port 80 -> 127.0.0.1:3000).
   Validasi struktur dilakukan di ronde1-test.js (bukan `nginx -t` karena nginx tidak terinstal).
4. Process manager: `ecosystem.config.js` (PM2) — autorestart bila crash.

## Error yang mungkin di VPS nyata + cara mengatasi
- Port sudah dipakai (EADDRINUSE) -> ganti PORT atau matikan proses lama (`pm2 delete` / `kill`).
- Firewall menutup port 80 -> buka port 80/443 (ufw allow 'Nginx Full').
- Aplikasi mati saat SSH ditutup -> pakai PM2/systemd, bukan `node app.js` langsung.
- Nginx 502 Bad Gateway -> aplikasi belum jalan di port 3000; cek `pm2 logs`.
