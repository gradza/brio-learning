// L14 Putaran 2 — perpustakaan-api
// Kuis baru: nilai query diambil lewat req.query.kategori (indeks 1).
const express = require("express");
const app = express();
const PORT = 3000;

const buku = [
  { id: 1, judul: "Laskar Pelangi", penulis: "Andrea Hirata", tahun: 2005, kategori: "fiksi" },
  { id: 2, judul: "Bumi Manusia", penulis: "Pramoedya Ananta Toer", tahun: 1980, kategori: "fiksi" },
  { id: 3, judul: "Filosofi Teras", penulis: "Henry Manampiring", tahun: 2018, kategori: "nonfiksi" },
  { id: 4, judul: "Atomic Habits", penulis: "James Clear", tahun: 2018, kategori: "nonfiksi" },
  { id: 5, judul: "Negeri 5 Menara", penulis: "Ahmad Fuadi", tahun: 2009, kategori: "fiksi" },
];

app.get("/api/status", (req, res) => {
  res.json({ status: "ok", jumlahBuku: buku.length });
});

app.get("/api/buku", (req, res) => {
  let hasil = buku;
  const kategori = (req.query.kategori || "").toLowerCase();
  const penulis = (req.query.penulis || "").toLowerCase();
  if (kategori) hasil = hasil.filter((b) => b.kategori.toLowerCase() === kategori);
  if (penulis) hasil = hasil.filter((b) => b.penulis.toLowerCase().includes(penulis));
  res.json(hasil);
});

app.get("/api/buku/:id", (req, res) => {
  const item = buku.find((b) => b.id === Number(req.params.id));
  if (!item) return res.status(404).json({ error: "Buku tidak ditemukan" });
  res.json(item);
});

app.use((req, res) => {
  res.status(404).json({ error: "Rute tidak ditemukan" });
});

app.listen(PORT, () => {
  console.log(`Server perpustakaan-api berjalan di http://localhost:${PORT}`);
});
