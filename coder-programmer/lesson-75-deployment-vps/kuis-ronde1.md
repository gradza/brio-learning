# L75 Kuis Ronde 1 (Space)
Q: Fungsi utama Nginx sebagai reverse proxy?
A: Menerima permintaan internet dan meneruskannya ke aplikasi di port lokal.
Verifikasi: nginx.conf — `listen 80` + `proxy_pass http://127.0.0.1:3000`; app Node
merespons Hello World di port 3000 (ronde1-test.js). BENAR.
SUBSTITUSI: nginx & VPS sungguhan tidak ada; Node lokal + PM2 config + file Nginx tervalidasi.
