// L48 Review 2 — server POST /ongkir (tarif dari "database" TARIF_DB).
// Layanan tersedia: reguler, ekspres. Layanan lain -> 400 (tidak tersedia di DB).
const http = require('node:http');
const { hitungOngkir } = require('./review2_ongkir.js');

// "Database" tarif: layanan yang tersedia + pengalinya (di dunia nyata ini tabel DB)
const TARIF_DB = {
  reguler: { pengali: 1, tersedia: true },
  ekspres: { pengali: 2, tersedia: true },
  kilat: { pengali: 3, tersedia: false }, // ada di katalog, tapi sedang tidak tersedia
};

const server = http.createServer((req, res) => {
  const url = new URL(req.url, `http://${req.headers.host}`);
  if (req.method === 'POST' && url.pathname === '/ongkir') {
    let data = '';
    req.on('data', (potong) => { data += potong; });
    req.on('end', () => {
      try {
        const { berat, jarak, layanan } = JSON.parse(data);
        const tarif = TARIF_DB[layanan];
        if (!tarif) {
          res.writeHead(400, { 'Content-Type': 'application/json' });
          return res.end(JSON.stringify({ error: `Layanan '${layanan}' tidak ditemukan` }));
        }
        if (!tarif.tersedia) {
          res.writeHead(400, { 'Content-Type': 'application/json' });
          return res.end(JSON.stringify({ error: `Layanan '${layanan}' sedang tidak tersedia` }));
        }
        const ongkir = hitungOngkir(berat, jarak, layanan);
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ ongkir, layanan, mataUang: 'IDR' }));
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

const PORT = 3003;
server.listen(PORT, () => console.log(`L48 Review 2 server jalan di http://localhost:${PORT}`));
