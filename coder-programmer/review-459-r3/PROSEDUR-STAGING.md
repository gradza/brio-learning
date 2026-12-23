# Prosedur staging di VPS yang sama (459 ronde 3, simulasi)

PENGGANTI JUJUR: tidak ada VPS sungguhan yang disentuh dan nginx tidak
tersedia di VM ini, jadi `nginx -t` tidak benar-benar dijalankan; urutan
langkahnya disimulasikan dan di-assert di main.py. Artefak di folder ini
(nginx-staging.conf, app-staging.service, app-staging.env.example) adalah
berkas nyata yang akan dipasang di VPS sungguhan.

## Pasang staging (produksi tidak disentuh)

1. `dig +short staging.contoh.id` dan `dig +short app.contoh.id` -> IP VPS
   yang sama; produksi tetap versi lama selama staging diuji.
2. Pengguna non-root `app-staging`, kode di `/srv/app-staging`,
   `/etc/app-staging.env` (chmod 600) berisi HOST=127.0.0.1, PORT=3001.
3. Pasang `app-staging.service`, lalu `systemctl daemon-reload` dan
   `systemctl enable --now app-staging`.
4. Verifikasi lokal dulu: `curl http://127.0.0.1:3001/` membalas versi
   staging; `ss -tlnp` menunjukkan 3001 hanya di 127.0.0.1.
5. Firewall TIDAK diubah: hanya 80/443 terbuka, 3000/3001 tetap tertutup
   dari luar (akses aplikasi hanya lewat Nginx).
6. Pasang server block staging (basic-auth + allowlist IP tim), jalankan
   `nginx -t`, dan HANYA bila sukses `systemctl reload nginx`.
7. Uji berlapis: HTTPS staging tanpa auth -> 401, dari IP di luar
   allowlist -> 403, dengan auth dari IP tim -> 200 versi baru; HTTPS
   produksi tetap 200 versi lama.
8. Uji ketahanan: `kill <PID staging>` -> systemd (Restart=on-failure)
   menghidupkan PID baru; produksi tidak ikut terganggu.

## Hapus staging

1. `systemctl disable --now app-staging`
2. Hapus symlink server block staging dari sites-enabled.
3. `nginx -t` lalu `systemctl reload nginx` (urutan sama: uji dulu).
4. Hapus unit `app-staging.service`, `systemctl daemon-reload`.
5. Hapus `/srv/app-staging`, `/etc/app-staging.env`,
   `/etc/nginx/.htpasswd-staging`, dan sertifikat staging bila tak dipakai.
6. Verifikasi akhir: `ss -tlnp` tidak lagi menunjukkan 3001, firewall tetap
   hanya 80/443, HTTPS produksi tetap 200 versi lama.
