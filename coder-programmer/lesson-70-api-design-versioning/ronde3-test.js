// L70 Ronde 3 — latihan BARU: rate limit simulasi + idempotency key peminjaman ganda
const assert = require('assert');
// Rate limiter sederhana: max 3 request/menit per anggota
class RateLimiter {
  constructor(limit) { this.limit = limit; this.hits = new Map(); }
  boleh(kunci) {
    const now = Date.now();
    const arr = (this.hits.get(kunci) || []).filter((t) => now - t < 60000);
    if (arr.length >= this.limit) return false;
    arr.push(now); this.hits.set(kunci, arr); return true;
  }
}
const rl = new RateLimiter(3);
assert.deepStrictEqual([rl.boleh('a'), rl.boleh('a'), rl.boleh('a'), rl.boleh('a')], [true, true, true, false]);
assert.strictEqual(rl.boleh('b'), true); // anggota lain tidak terpengaruh
console.log('Rate limit 3/menit: request ke-4 anggota A ditolak (429), anggota B lolos. OK');
// Idempotency: kirim peminjaman sama 2x dengan kunci sama -> hanya 1 peminjaman dibuat
const dibuat = new Map();
function pinjam(idemKey, buku_id) {
  if (dibuat.has(idemKey)) return { duplikat: true, data: dibuat.get(idemKey) };
  const p = { id: dibuat.size + 1, buku_id, status: 'dipinjam' };
  dibuat.set(idemKey, p); return { duplikat: false, data: p };
}
const p1 = pinjam('key-abc', 2), p2 = pinjam('key-abc', 2);
assert.strictEqual(p1.duplikat, false); assert.strictEqual(p2.duplikat, true);
assert.strictEqual(p1.data.id, p2.data.id);
console.log('Idempotency: kirim ulang kunci sama -> 1 peminjaman saja, bukan 2. OK');
console.log('PASS Ronde 3: rate limiting + idempotency key terverifikasi.');
