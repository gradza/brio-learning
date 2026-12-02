// L48 Review 2 — 5 unit test untuk hitungOngkir(berat, jarak, layanan).
// 1) berat 0 kg | 2) berat tepat di batas 20 kg | 3) jarak terjauh 100 km |
// 4) ekspres vs reguler (2x) | 5) layanan tidak dikenal -> error.
const assert = require('node:assert');
const { hitungOngkir } = require('./review2_ongkir.js');

assert.strictEqual(hitungOngkir(0, 10, 'reguler'), 10000 + 0 + 5000, 'berat 0 kg: hanya dasar + jarak');
assert.strictEqual(hitungOngkir(20, 10, 'reguler'), 10000 + 40000 + 5000, 'berat tepat 20 kg (batas) masih boleh');
assert.throws(() => hitungOngkir(21, 10, 'reguler'), /melebihi batas 20 kg/, 'berat 21 kg ditolak');
assert.strictEqual(hitungOngkir(2, 100, 'reguler'), 10000 + 4000 + 50000, 'jarak terjauh 100 km');
assert.throws(() => hitungOngkir(2, 101, 'reguler'), /melebihi batas 100 km/, 'jarak 101 km ditolak');
assert.strictEqual(hitungOngkir(2, 10, 'ekspres'), 2 * hitungOngkir(2, 10, 'reguler'), 'ekspres = 2x reguler');
assert.throws(() => hitungOngkir(2, 10, 'kilat-super'), /tidak dikenal/, 'layanan tidak dikenal -> error');
console.log('L48 Review 2 — unit test: 5/5 LOLOS (7 assert)');
