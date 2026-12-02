// L14 Putaran 3 — API mini toko buku
// Kuis baru: req.params dari segmen dinamis path (/buku/:id), req.query dari ?kunci=nilai (indeks 2).
const express = require("express");
const app = express();
const PORT = 3000;

const buku = [
  { id: 1, judul: "Sang Pemimpi", penulis: "Andrea Hirata", kategori: "Fiksi", harga: 89000 },
  { id: 2, judul: "Ronggeng Dukuh Paruk", penulis: "Ahmad Tohari", kategori: "Fiksi", harga: 75000 },
  { id: 3, judul: "Sapiens", penulis: "Yuval Noah Harari", kategori: "Nonfiksi", harga: 129000 },
  { id: 4, judul: "Deep Work", penulis: "Cal Newport", kategori: "Nonfiksi", harga: 99000 },
  { id: 5, judul: "Ayat-Ayat Cinta", penulis: "Habiburrahman El Shirazy", kategori: "Fiksi", harga: 85000 },
];

// Middleware: catat method dan URL setiap request
app.use((req, res, next) => {
  console.log(`[LOG] ${req.method} ${req.url}`);
  next();
});

app.get("/", (req, res) => {
  res.json({ pesan: "Selamat datang di API Toko Buku!", jumlahBuku: buku.length });
});

app.get("/buku", (req, res) => {
  let hasil = buku;
  if (req.query.kategori) {
    const k = req.query.kategori.toLowerCase();
    hasil = hasil.filter((b) => b.kategori.toLowerCase() === k);
  }
  if (req.query.penulis) {
    const p = req.query.penulis.toLowerCase();
    hasil = hasil.filter((b) => b.penulis.toLowerCase().includes(p));
  }
  res.json(hasil);
});

app.get("/buku/:id", (req, res) => {
  const item = buku.find((b) => b.id === Number(req.params.id));
  if (!item) return res.status(404).json({ error: "Buku tidak ditemukan" });
  res.json(item);
});

app.listen(PORT, () => {
  console.log(`Server toko-buku-api berjalan di http://localhost:${PORT}`);
});
