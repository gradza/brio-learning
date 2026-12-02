// L69 Ronde 1 — Cache-aside + TTL 5 detik (SUBSTITUSI: redis-server TIDAK terinstal di VM,
// jadi dipakai cache in-memory Node Map + TTL — perilaku sama: get/set/expire).
// API setara Redis: SET key value EX 5, GET key, DEL key.
const http = require('http');
class Cache {
  constructor() { this.store = new Map(); }
  set(k, v, ttlSec) { this.store.set(k, { v, exp: Date.now() + ttlSec * 1000 }); }
  get(k) {
    const e = this.store.get(k);
    if (!e) return null;
    if (Date.now() > e.exp) { this.store.delete(k); return null; }
    return e.v;
  }
}
const cache = new Cache();
// "DB" palsu
const DB = { 1: { id: 1, nama: 'Kopi Arabika', harga: 85000 },
             2: { id: 2, nama: 'Teh Hijau', harga: 45000 } };
const dbQuery = (id) => new Promise((res) => setTimeout(() => res(DB[id] || null), 50));
const server = http.createServer(async (req, res) => {
  const m = req.url.match(/^\/produk\/(\d+)$/);
  if (!m) { res.writeHead(404); return res.end('Not found'); }
  const id = m[1];
  const hit = cache.get(`produk:${id}`);
  if (hit) { res.writeHead(200, { 'Content-Type': 'application/json' });
    return res.end(JSON.stringify({ sumber: 'cache', data: hit })); }
  const data = await dbQuery(id);
  if (!data) { res.writeHead(404); return res.end(JSON.stringify({ error: 'tidak ada' })); }
  cache.set(`produk:${id}`, data, 5); // TTL 5 detik
  res.writeHead(200, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify({ sumber: 'db', data }));
});
server.listen(3101, () => console.log('L69 server :3101'));
