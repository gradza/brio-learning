// Pelajaran 14 — Server Pertama dengan Node.js dan Express (Putaran 1)
// Tiga endpoint: GET / (sambutan), GET /produk (array 3 produk JSON),
// GET /produk/:id (satu produk berdasarkan ID). Dijalankan dengan node.

const express = require("express");
const app = express();

const produk = [
  { id: 1, nama: "Buku Belajar Python", harga: 89000 },
  { id: 2, nama: "Buku JavaScript untuk Pemula", harga: 99000 },
  { id: 3, nama: "Buku Desain Sistem", harga: 129000 },
];

app.get("/", (req, res) => {
  res.json({ pesan: "Selamat datang di server toko buku!" });
});

app.get("/produk", (req, res) => {
  res.json(produk);
});

app.get("/produk/:id", (req, res) => {
  const item = produk.find((p) => p.id === Number(req.params.id));
  if (!item) {
    return res.status(404).json({ error: "Produk tidak ditemukan" });
  }
  res.json(item);
});

app.listen(3000, () => {
  console.log("Server berjalan di http://localhost:3000");
});
