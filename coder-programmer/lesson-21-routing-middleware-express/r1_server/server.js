// L21 — Routing dan Middleware di Express (Putaran 1)
// Middleware: pencatat request + pemeriksa x-api-key.
// Route: GET /produk, GET /produk/:id, POST /produk (validasi nama wajib diisi).
// Jalankan: node server.js  (port 3000)
// Uji: curl dengan header -H "x-api-key: rahasia123"

const express = require("express");
const app = express();
const PORT = 3000;
const API_KEY = "rahasia123";

// Data contoh di memori (bukan database — itu L22).
let produk = [
  { id: 1, nama: "Buku Python", harga: 75000 },
  { id: 2, nama: "Buku JavaScript", harga: 85000 },
  { id: 3, nama: "Pensil 2B", harga: 5000 },
];
let nextId = 4;

// 1) Middleware pencatat request — dipasang paling awal agar mencatat semua request.
function catatRequest(req, res, next) {
  console.log(`[${new Date().toISOString()}] ${req.method} ${req.url}`);
  next(); // tanpa next(), request berhenti di sini dan tidak sampai ke handler
}
app.use(catatRequest);

// 2) Body parser JSON bawaan Express (middleware bawaan, sebelum route POST).
app.use(express.json());

// 3) Middleware pemeriksa x-api-key — menolak request tanpa header yang benar.
function periksaApiKey(req, res, next) {
  if (req.headers["x-api-key"] !== API_KEY) {
    return res.status(401).json({ error: "Unauthorized: header x-api-key wajib dan harus benar" });
  }
  next();
}
app.use(periksaApiKey);

// Route: daftar semua produk (mendukung ?cari= untuk filter sederhana).
app.get("/produk", (req, res) => {
  const { cari } = req.query;
  const hasil = cari
    ? produk.filter((p) => p.nama.toLowerCase().includes(cari.toLowerCase()))
    : produk;
  res.json(hasil);
});

// Route: satu produk berdasarkan :id (parameter dinamis).
app.get("/produk/:id", (req, res) => {
  const item = produk.find((p) => p.id === Number(req.params.id));
  if (!item) return res.status(404).json({ error: "Produk tidak ditemukan" });
  res.json(item);
});

// Route: buat produk baru — validasi: nama wajib diisi.
app.post("/produk", (req, res) => {
  const { nama, harga } = req.body ?? {};
  if (!nama || String(nama).trim() === "") {
    return res.status(400).json({ error: "Validasi gagal: field 'nama' wajib diisi" });
  }
  const baru = { id: nextId++, nama: String(nama).trim(), harga: Number(harga) || 0 };
  produk.push(baru);
  res.status(201).json(baru);
});

// Middleware error khusus (4 parameter) — dipasang paling akhir.
app.use((err, req, res, next) => {
  console.error("ERROR:", err.message);
  res.status(500).json({ error: "Terjadi kesalahan server" });
});

app.listen(PORT, () => console.log(`Server jalan di http://localhost:${PORT}`));
