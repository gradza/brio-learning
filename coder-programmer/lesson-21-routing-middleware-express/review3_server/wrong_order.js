// BUKTI URUTAN ROUTE (sengaja SALAH): GET /pesanan/:id didefinisikan
// SEBELUM GET /pesanan/ringkasan. Akibatnya request GET /pesanan/ringkasan
// cocok duluan dengan pola /pesanan/:id (id = 'ringkasan'), lalu ditolak
// validateId dengan 400 — handler ringkasan tidak pernah tercapai.
// Jalankan: node wrong_order.js  ->  http://localhost:3003
const express = require('express');
const app = express();
app.use(express.json());

let pesanan = [
  { id: 1, item: 'Kopi', jumlah: 2, status: 'baru' },
  { id: 2, item: 'Teh', jumlah: 1, status: 'diproses' },
];

function validateId(req, res, next) {
  const id = Number(req.params.id);
  if (!Number.isInteger(id) || id <= 0) {
    return res.status(400).json({ error: 'ID pesanan harus berupa angka' });
  }
  req.pesananId = id;
  next();
}

// URUTAN DIBALIK (salah): :id dulu, ringkasan belakangan.
app.get('/pesanan/:id', validateId, (req, res) => {
  const found = pesanan.find((p) => p.id === req.pesananId);
  if (!found) return res.status(404).json({ error: 'Pesanan tidak ditemukan' });
  res.json(found);
});

app.get('/pesanan/ringkasan', (req, res) => {
  res.json({ totalPesanan: pesanan.length, totalItem: pesanan.reduce((s, p) => s + p.jumlah, 0) });
});

app.listen(3003, () => {
  console.log('Server (urutan salah) jalan di http://localhost:3003');
});
