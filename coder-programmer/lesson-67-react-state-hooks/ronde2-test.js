// L67 Ronde 2 — uji filter + edit (logika yang sama dengan ronde2.jsx)
const assert = require('assert');
let items = [{ id: 1, nama: 'Susu', dibeli: false }, { id: 2, nama: 'Roti', dibeli: true }];
const tampil = (f) => items.filter((i) => f === 'semua' || (f === 'belum' ? !i.dibeli : i.dibeli));
assert.deepStrictEqual(tampil('semua').map((i) => i.nama), ['Susu', 'Roti']);
assert.deepStrictEqual(tampil('belum').map((i) => i.nama), ['Susu']);
assert.deepStrictEqual(tampil('dibeli').map((i) => i.nama), ['Roti']);
items = items.map((i) => (i.id === 1 ? { ...i, nama: 'Susu UHT' } : i));
assert.strictEqual(tampil('semua')[0].nama, 'Susu UHT');
items = items.map((i) => (i.id === 1 ? { ...i, dibeli: true } : i));
assert.deepStrictEqual(tampil('belum'), []);
console.log('PASS Ronde 2: filter Semua/Belum/Dibeli + edit nama benar.');
