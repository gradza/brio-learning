// review2_app.js — L28 Putaran 2: "satu image, banyak container"
// Aplikasi Node.js sederhana yang membaca pesan dan port dari environment
// variable, BUKAN dari nilai yang ditulis statis di kode.
//   PESAN : pesan yang ditampilkan (default: "Halo dari Container")
//   PORT  : port HTTP (default: 3000)
// Dengan begitu SATU image yang sama bisa menghasilkan banyak container
// berbeda hanya dengan mengubah environment saat `docker run -e ... -p ...`.
const http = require("http");

const PESAN = process.env.PESAN || "Halo dari Container";
const PORT = Number(process.env.PORT) || 3000;

const server = http.createServer((req, res) => {
  res.writeHead(200, { "Content-Type": "text/plain; charset=utf-8" });
  res.end(PESAN + "\n");
});

server.listen(PORT, () => {
  console.log(`Server jalan di port ${PORT} dengan PESAN="${PESAN}"`);
});
