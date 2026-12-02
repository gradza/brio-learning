// L75 Ronde 1 — Aplikasi Node.js Hello World (SUBSTITUSI: tanpa VPS sungguhan,
// dijalankan lokal + process manager + file konfigurasi Nginx; lihat README-ronde1.md)
const http = require('http');
const port = process.env.PORT || 3000;
http.createServer((req, res) => {
  res.writeHead(200, { 'Content-Type': 'text/plain' });
  res.end('Hello World dari VPS (simulasi lokal)!\n');
}).listen(port, () => console.log(`App jalan di port ${port}`));
