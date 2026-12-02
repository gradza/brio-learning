// L21 — Routing dan Middleware di Express (Putaran 3)
// API manajemen pesanan di resource /pesanan (bukan /produk, bukan /buku).
// Jalankan: node server.js  ->  http://localhost:3002
// Log request tersimpan di server.log
const express = require('express');
const fs = require('fs');
const app = express();
const PORT = 3002;

// Data in-memory (awal)
let pesanan = [
  { id: 1, item: 'Kopi', jumlah: 2, status: 'baru' },
  { id: 2, item: 'Teh', jumlah: 1, status: 'diproses' },
];
let nextId = 3;

// 1) Middleware global pencatat request: method, URL, status, durasi.
//    Durasi diukur dari Date.now() saat request masuk sampai res 'finish'.
function catatRequest(req, res, next) {
  const mulai = Date.now();
  res.on('finish', () => {
    const durasi = Date.now() - mulai;
    const baris = `${new Date().toISOString()} ${req.method} ${req.originalUrl} -> ${res.statusCode} (${durasi}ms)\n`;
    fs.appendFileSync('server.log', baris);
    console.log(baris.trim());
  });
  next();
}

app.use(catatRequest);
app.use(express.json());

// 4) Middleware khusus: hanya admin (header x-role: admin) yang boleh lanjut.
function requireAdmin(req, res, next) {
  if (req.headers['x-role'] !== 'admin') {
    return res.status(403).json({ error: 'Forbidden: hanya admin yang boleh melakukan aksi ini' });
  }
  next();
}

// 3) Middleware khusus: id di route :id harus angka bulat positif.
function validateId(req, res, next) {
  const id = Number(req.params.id);
  if (!Number.isInteger(id) || id <= 0) {
    return res.status(400).json({ error: 'ID pesanan harus berupa angka' });
  }
  req.pesananId = id;
  next();
}

// 5) Middleware khusus validasi body (POST & PUT): item string tidak kosong,
//    jumlah angka > 0.
function validasiPesanan(req, res, next) {
  const { item, jumlah } = req.body || {};
  if (typeof item !== 'string' || item.trim() === '') {
    return res.status(400).json({ error: "Validasi gagal: field 'item' wajib berupa string tidak kosong" });
  }
  if (typeof jumlah !== 'number' || jumlah <= 0) {
    return res.status(400).json({ error: "Validasi gagal: field 'jumlah' wajib berupa angka lebih dari 0" });
  }
  next();
}

// 6) Route.
// PENTING — URUTAN ROUTE: GET /pesanan/ringkasan HARUS didefinisikan SEBELUM
// GET /pesanan/:id. Kalau dibalik, '/pesanan/ringkasan' cocok dengan pola
// '/pesanan/:id' (id = 'ringkasan') dan tidak pernah sampai ke handler ringkasan.
// (Bukti pembalikan ada di wrong_order.js + review3_test.sh bagian akhir.)
app.get('/pesanan', (req, res) => {
  let hasil = pesanan;
  if (req.query.status) {
    hasil = hasil.filter((p) => p.status === req.query.status);
  }
  res.json(hasil);
});

app.get('/pesanan/ringkasan', (req, res) => {
  const totalPesanan = pesanan.length;
  const totalItem = pesanan.reduce((sum, p) => sum + p.jumlah, 0);
  res.json({ totalPesanan, totalItem });
});

app.get('/pesanan/:id', validateId, (req, res) => {
  const found = pesanan.find((p) => p.id === req.pesananId);
  if (!found) {
    return res.status(404).json({ error: 'Pesanan tidak ditemukan' });
  }
  res.json(found);
});

app.post('/pesanan', requireAdmin, validasiPesanan, (req, res) => {
  const baru = {
    id: nextId++,
    item: req.body.item.trim(),
    jumlah: req.body.jumlah,
    status: 'baru', // status default
  };
  pesanan.push(baru);
  res.status(201).json(baru);
});

app.put('/pesanan/:id', requireAdmin, validateId, validasiPesanan, (req, res) => {
  const found = pesanan.find((p) => p.id === req.pesananId);
  if (!found) {
    return res.status(404).json({ error: 'Pesanan tidak ditemukan' });
  }
  found.item = req.body.item.trim();
  found.jumlah = req.body.jumlah;
  if (typeof req.body.status === 'string' && req.body.status.trim() !== '') {
    found.status = req.body.status.trim();
  }
  res.json(found);
});

// 7) Middleware 404 untuk route yang tidak dikenal.
app.use((req, res) => {
  res.status(404).json({ error: 'Route tidak ditemukan' });
});

// 7) Error-handling middleware 4 parameter — paling akhir.
app.use((err, req, res, next) => {
  console.error('ERROR:', err);
  res.status(500).json({ error: 'Terjadi kesalahan pada server' });
});

app.listen(PORT, () => {
  console.log(`Server jalan di http://localhost:${PORT}`);
});
