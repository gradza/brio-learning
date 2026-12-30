# 587 — Deployment ke VPS: Dari Localhost Menjadi Bisa Diakses Publik
Track: DevOps & Cloud | 26 Des 2026

## Konsep (kata sendiri)
VPS adalah komputer virtual cloud yang dikelola sendiri: masuk SSH, pasang runtime/Docker, ambil kode, atur variabel lingkungan, jalankan aplikasi sebagai layanan yang hidup lagi setelah reboot (systemd/container restart policy). Aplikasi berjalan di port internal (mis. 3000); reverse proxy (Nginx/Caddy) menerima permintaan publik 80/443 dan meneruskannya ke aplikasi, sekaligus membantu HTTPS (Caddy/Certbot). Endpoint /health dan akses log adalah alat verifikasi dasar.

## Latihan & uji
Sesuai saran latihan (belum punya VPS -> simulasi lokal): main.py menjalankan server HTTP sungguhan di localhost, reverse_proxy() meneruskan /health (200 ok) dan menolak rute tak dikenal (502), server dihentikan lalu dijalankan ulang dan health lulus lagi, model pengawas restart policy, dan checklist deploy 10 butir termasuk perintah log. Assert lulus.

## Kuis
Q: Apa peran reverse proxy pada deployment VPS?
A: Menerima permintaan publik dan meneruskannya ke aplikasi internal. Alasan: aplikasi tetap di port internal; proxy menangani pintu publik, HTTPS, dan routing.

## Refleksi
Health check lewat proxy (bukan langsung ke app) membuktikan seluruh rantai publik, bukan hanya prosesnya hidup.

## Catatan jujur
SIMULASI lokal sesuai instruksi latihan: tidak ada VPS/SSH/Nginx sungguhan; server HTTP Python stdlib nyata di localhost, proxy dimodelkan fungsi. Lokal, tanpa commit GitHub.
