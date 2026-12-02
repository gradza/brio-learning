// L69 Ronde 3 — latihan BARU: ukur kecepatan cache vs DB + TTL berbeda per jenis data
const assert = require('assert');
class Cache {
  constructor() { this.store = new Map(); }
  set(k, v, ttl) { this.store.set(k, { v, exp: Date.now() + ttl * 1000 }); }
  get(k) { const e = this.store.get(k); if (!e) return null;
    if (Date.now() > e.exp) { this.store.delete(k); return null; } return e.v; }
}
const cache = new Cache();
const dbQuery = () => new Promise((r) => setTimeout(() => r({ id: 1 }), 50)); // DB lambat 50ms
async function main() {
  // TTL berbeda: data produk 300 dtk, data harga promo 10 dtk (berubah cepat)
  cache.set('produk:1', { id: 1 }, 300);
  cache.set('promo:1', { diskon: 10 }, 10);
  let t0 = performance.now(); cache.get('produk:1'); const tCache = performance.now() - t0;
  t0 = performance.now(); await dbQuery(); const tDb = performance.now() - t0;
  console.log(`Cache hit: ${tCache.toFixed(3)}ms vs DB: ${tDb.toFixed(1)}ms (cache ~${Math.round(tDb / Math.max(tCache, 0.001))}x lebih cepat)`);
  assert.ok(tCache < tDb);
  console.log('PASS Ronde 3: cache jauh lebih cepat dari DB; TTL disesuaikan dengan kecepatan perubahan data.');
}
main();
