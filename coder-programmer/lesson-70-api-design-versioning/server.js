// L70 Ronde 1 — implementasi API perpustakaan v1 (Node http murni) + pagination
const http = require('http');
let buku = [
  { id: 1, judul: 'Laskar Pelangi', penulis: 'Andrea Hirata', tahun: 2005, tersedia: true },
  { id: 2, judul: 'Bumi Manusia', penulis: 'Pramoedya', tahun: 1980, tersedia: true },
  { id: 3, judul: 'Filosofi Teras', penulis: 'Henry Manampiring', tahun: 2018, tersedia: true },
  { id: 4, judul: 'Atomic Habits', penulis: 'James Clear', tahun: 2018, tersedia: true },
  { id: 5, judul: 'Sapiens', penulis: 'Yuval Noah Harari', tahun: 2011, tersedia: true },
];
let peminjaman = [];
const kirim = (res, kode, obj) => { res.writeHead(kode, { 'Content-Type': 'application/json' }); res.end(JSON.stringify(obj)); };
const bacaBody = (req) => new Promise((res) => { let b = ''; req.on('data', (c) => (b += c)); req.on('end', () => res(JSON.parse(b || '{}'))); });
const server = http.createServer(async (req, res) => {
  const u = new URL(req.url, 'http://x');
  if (req.method === 'GET' && u.pathname === '/v1/buku') {
    const page = Math.max(1, +u.searchParams.get('page') || 1);
    const limit = Math.max(1, +u.searchParams.get('limit') || 10);
    const mulai = (page - 1) * limit;
    return kirim(res, 200, { data: buku.slice(mulai, mulai + limit), page, limit, total: buku.length, total_pages: Math.ceil(buku.length / limit) });
  }
  const m = u.pathname.match(/^\/v1\/buku\/(\d+)$/);
  if (req.method === 'GET' && m) {
    const b = buku.find((x) => x.id === +m[1]);
    return b ? kirim(res, 200, b) : kirim(res, 404, { error: 'buku tidak ditemukan' });
  }
  if (req.method === 'POST' && u.pathname === '/v1/peminjaman') {
    const body = await bacaBody(req);
    const b = buku.find((x) => x.id === body.buku_id);
    if (!b) return kirim(res, 404, { error: 'buku tidak ditemukan' });
    if (!b.tersedia) return kirim(res, 409, { error: 'buku sedang dipinjam' });
    b.tersedia = false;
    const p = { id: peminjaman.length + 1, buku_id: body.buku_id, anggota_id: body.anggota_id, tanggal_pinjam: '2026-11-24', tanggal_kembali: null, status: 'dipinjam' };
    peminjaman.push(p);
    return kirim(res, 201, p);
  }
  return kirim(res, 404, { error: 'endpoint tidak dikenal' });
});
server.listen(3102, () => console.log('L70 server :3102'));
