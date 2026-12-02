// L48 Review 3 — server POST /daftar untuk skenario E2E (1 jalur bahagia).
// Database: file JSON lokal (r3_pengguna.json). Mailer: palsu yang mencatat.
const http = require('node:http');
const path = require('node:path');
const { daftarPengguna } = require('./review3_db.js');

const DB_PATH = path.join(__dirname, 'r3_pengguna.json');
const mailer = { terkirim: [], kirim(email, subjek) { this.terkirim.push({ email, subjek }); } };

const server = http.createServer((req, res) => {
  const url = new URL(req.url, `http://${req.headers.host}`);
  if (req.method === 'POST' && url.pathname === '/daftar') {
    let data = '';
    req.on('data', (potong) => { data += potong; });
    req.on('end', () => {
      try {
        const { email, password } = JSON.parse(data);
        const hasil = daftarPengguna(email, password, { dbPath: DB_PATH, mailer });
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify(hasil));
      } catch (e) {
        res.writeHead(400, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ error: e.message }));
      }
    });
    return;
  }
  res.writeHead(404, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify({ error: 'Rute tidak ditemukan' }));
});

const PORT = 3005;
server.listen(PORT, () => console.log(`L48 Review 3 server jalan di http://localhost:${PORT}`));
