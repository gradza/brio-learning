// L48 — server kecil: endpoint POST /total memakai hitungTotal (untuk integration test)
const http = require('node:http');
const { hitungTotal } = require('./r1_total.js');

const server = http.createServer((req, res) => {
  if (req.method === 'POST' && req.url === '/total') {
    let body = '';
    req.on('data', (c) => { body += c; });
    req.on('end', () => {
      try {
        const { items } = JSON.parse(body || '{}');
        if (!Array.isArray(items)) throw new Error('items harus array');
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ total: hitungTotal(items) }));
      } catch (e) {
        res.writeHead(400, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ pesan: e.message }));
      }
    });
    return;
  }
  res.writeHead(404, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify({ pesan: 'Tidak ditemukan' }));
});

if (require.main === module) {
  server.listen(3000, () => console.log('L48 server di port 3000'));
}
module.exports = { server };
