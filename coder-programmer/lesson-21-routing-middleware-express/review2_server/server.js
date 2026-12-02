// L21 — Routing dan Middleware di Express (Putaran 2)
// Server /buku dengan rantai middleware berurutan + validasi yang dapat dipakai ulang.
// Jalankan: node server.js  (port 3001)
// Uji: curl (lihat review2_test.sh untuk seluruh kasus uji)

const express = require("express");
const fs = require("fs");
const app = express();
const PORT = 3001;

// Data in-memory: array objek {id, judul, harga}
let buku = [
  { id: 1, judul: "Belajar JavaScript", harga: 85000 },
  { id: 2, judul: "Python untuk Pemula", harga: 75000 },
  { id: 3, judul: "Algoritma dan Struktur Data", harga: 120000 },
];
let nextId = 4;

// 1) Middleware logger global — dipasang PALING PERTAMA.
//    Catat waktu mulai; saat respons selesai catat method, URL, status, durasi (ms).
function logger(req, res, next) {
  const mulai = Date.now();
  res.on("finish", () => {
    const durasi = Date.now() - mulai;
    const baris = `[${new Date().toISOString()}] ${req.method} ${req.originalUrl} -> ${res.statusCode} (${durasi}ms)`;
    console.log(baris);
    fs.appendFileSync("server.log", baris + "\n");
  });
  next();
}
app.use(logger);

// Body parser JSON (middleware bawaan, sebelum route yang butuh req.body).
app.use(express.json());

// 2) Middleware cekAdmin — HANYA untuk POST, PUT, DELETE /buku.
//    Tolak 403 jika header x-role bukan 'admin'. GET tetap publik.
function cekAdmin(req, res, next) {
  if (req.headers["x-role"] !== "admin") {
    return res.status(403).json({ error: "Forbidden: hanya admin yang boleh mengubah data buku (header x-role: admin wajib)" });
  }
  next();
}

// 3) Middleware validasiId — semua route dengan :id.
//    id harus angka bulat positif, jika tidak 400.
function validasiId(req, res, next) {
  const id = Number(req.params.id);
  if (!Number.isInteger(id) || id <= 0) {
    return res.status(400).json({ error: "Validasi gagal: id harus berupa angka bulat positif" });
  }
  req.bukuId = id;
  next();
}

// 4) Middleware validasiBuku — dapat dipakai ulang untuk POST dan PUT.
//    judul wajib string tidak kosong, harga wajib number > 0. Jangan tulis
//    validasi yang sama di dalam handler.
function validasiBuku(req, res, next) {
  const { judul, harga } = req.body || {};
  if (typeof judul !== "string" || judul.trim() === "") {
    return res.status(400).json({ error: "Validasi gagal: field 'judul' wajib berupa string tidak kosong" });
  }
  if (typeof harga !== "number" || Number.isNaN(harga) || harga <= 0) {
    return res.status(400).json({ error: "Validasi gagal: field 'harga' wajib berupa number lebih dari 0" });
  }
  next();
}

// 5) Routes
// GET /buku — publik, dukung ?search= untuk memfilter judul (case-insensitive).
app.get("/buku", (req, res) => {
  const { search } = req.query;
  let hasil = buku;
  if (search) {
    const kata = String(search).toLowerCase();
    hasil = buku.filter((b) => b.judul.toLowerCase().includes(kata));
  }
  res.json(hasil);
});

// GET /buku/:id — 404 jika tidak ditemukan.
app.get("/buku/:id", validasiId, (req, res) => {
  const item = buku.find((b) => b.id === req.bukuId);
  if (!item) return res.status(404).json({ error: "Buku tidak ditemukan" });
  res.json(item);
});

// POST /buku — hanya admin, validasi dipakai ulang, 201 jika berhasil.
app.post("/buku", cekAdmin, validasiBuku, (req, res) => {
  const item = { id: nextId++, judul: req.body.judul.trim(), harga: req.body.harga };
  buku.push(item);
  res.status(201).json(item);
});

// PUT /buku/:id — hanya admin, validasi dipakai ulang; 404 jika tidak ada, 200 jika berhasil.
app.put("/buku/:id", cekAdmin, validasiId, validasiBuku, (req, res) => {
  const item = buku.find((b) => b.id === req.bukuId);
  if (!item) return res.status(404).json({ error: "Buku tidak ditemukan" });
  item.judul = req.body.judul.trim();
  item.harga = req.body.harga;
  res.json(item);
});

// DELETE /buku/:id — hanya admin; 404 jika tidak ada, 204 jika berhasil.
app.delete("/buku/:id", cekAdmin, validasiId, (req, res) => {
  const idx = buku.findIndex((b) => b.id === req.bukuId);
  if (idx === -1) return res.status(404).json({ error: "Buku tidak ditemukan" });
  buku.splice(idx, 1);
  res.status(204).send();
});

// 6) Middleware 404 — paling akhir, menangkap route yang tidak dikenal.
app.use((req, res) => {
  res.status(404).json({ error: "Route tidak ditemukan" });
});

// Error handler 4 parameter (err, req, res, next) — paling akhir.
app.use((err, req, res, next) => {
  console.error("Error:", err.message);
  res.status(500).json({ error: "Kesalahan server: " + err.message });
});

app.listen(PORT, () => {
  console.log(`Server /buku jalan di http://localhost:${PORT}`);
});
