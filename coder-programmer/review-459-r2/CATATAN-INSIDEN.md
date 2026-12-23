# Catatan insiden deployment (459, simulasi tanpa VPS sungguhan)

- Gejala: https://app.contoh.id membalas 502 Bad Gateway.
- DNS: app.contoh.id -> IP VPS benar (dig +short cocok). Bukan DNS.
- Firewall: 80/443 terbuka (ufw status), koneksi TCP ke 443 berhasil.
  Bukan firewall.
- systemd: unit `app` inactive (proses mati setelah reboot, Restart belum
  terpasang). `systemctl restart app` menghidupkan proses; unit kini
  `Restart=on-failure` + `WantedBy=multi-user.target` (enable).
- Bukti port: `ss -tlnp` menunjukkan node mendengar di 127.0.0.1:3000,
  sedangkan nginx proxy_pass menunjuk 127.0.0.1:3001. `curl localhost:3000`
  = 200, `curl localhost:3001` = connection refused, error log nginx:
  `connect() failed (111: Connection refused) while connecting to upstream`.
- Perbaikan: proxy_pass diubah 3001 -> 3000, `nginx -t` sukses SEBELUM
  `systemctl reload nginx`, HTTP 80 membalas 301 ke HTTPS, HTTPS = 200.
- Pencegahan: satu sumber kebenaran port (Environment=PORT=3000 di unit),
  health check curl localhost:3000 sesudah deploy, alert 5xx dari nginx.
