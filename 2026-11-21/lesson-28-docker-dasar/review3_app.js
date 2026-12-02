// review3_app.js — L28 Putaran 3: "satu image, banyak container"
// Aplikasi web kecil (Node.js, tanpa dependensi) yang menampilkan pesan dari
// environment variable APP_MESSAGE, BUKAN dari nilai statis di kode.
//   APP_MESSAGE : pesan yang ditampilkan (default: "Halo dari Container")
//   PORT        : port HTTP (default: 3000)
// Dengan begitu SATU image yang sama (aplikasi-saya:v1) bisa menghasilkan
// banyak container berbeda hanya dengan mengubah environment saat
// `docker run -e APP_MESSAGE=... -p ...`.
// Putaran 3 memakai APP_MESSAGE sesuai spesifikasi latihan (Putaran 2 memakai
// PESAN); nama file berbeda dari Putaran 2 agar tidak menimpa hasilnya.
const http = require("http");

const APP_MESSAGE = process.env.APP_MESSAGE || "Halo dari Container";
const PORT = Number(process.env.PORT) || 3000;

const server = http.createServer((req, res) => {
  res.writeHead(200, { "Content-Type": "text/plain; charset=utf-8" });
  res.end(APP_MESSAGE + "\n");
});

server.listen(PORT, () => {
  console.log(`Server jalan di port ${PORT} dengan APP_MESSAGE="${APP_MESSAGE}"`);
});
