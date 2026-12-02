// L69 Ronde 2 — latihan BARU: cache stampede/invalidasi — update produk -> cache dihapus (DEL)
const assert = require('assert');
class Cache {
  constructor() { this.store = new Map(); }
  set(k, v, ttl) { this.store.set(k, { v, exp: Date.now() + ttl * 1000 }); }
  get(k) { const e = this.store.get(k); if (!e) return null;
    if (Date.now() > e.exp) { this.store.delete(k); return null; } return e.v; }
  del(k) { this.store.delete(k); }
}
const cache = new Cache();
const DB = { 1: { id: 1, nama: 'Kopi', harga: 85000 } };
function bacaProduk(id) { // cache-aside
  const hit = cache.get(`produk:${id}`);
  if (hit) return { sumber: 'cache', data: hit };
  const data = DB[id]; cache.set(`produk:${id}`, data, 5);
  return { sumber: 'db', data };
}
function updateProduk(id, patch) { // tulis ke DB lalu INVALIDASI cache
  Object.assign(DB[id], patch); cache.del(`produk:${id}`);
}
assert.strictEqual(bacaProduk(1).sumber, 'db');
assert.strictEqual(bacaProduk(1).sumber, 'cache');
updateProduk(1, { harga: 90000 });
const r = bacaProduk(1);
assert.strictEqual(r.sumber, 'db');           // cache terhapus -> baca DB lagi
assert.strictEqual(r.data.harga, 90000);      // harga baru, bukan harga lama dari cache
assert.strictEqual(bacaProduk(1).sumber, 'cache');
console.log('PASS Ronde 2: invalidasi cache saat update bekerja — tidak ada data basi (stale).');
