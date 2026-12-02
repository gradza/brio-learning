// L33 Review 3 — "Penganalisis Kalimat & Filter Nilai"
// Kalimat bebas (11 kata) -> split(' '), hapus duplikat + kata < 3 huruf,
// tampilkan jumlah unik, kata terpanjang/terpendek + panjangnya; urutkan unik
// berdasarkan panjang (terpendek->terpanjang), balik, huruf besar, join(' - ').
// Nilai ujian [55,78,92,88,61,95,73]: lulus >= 75, hitung yang lulus,
// nilai tertinggi kedua dari seluruh array.
const kalimat = 'Belajar pemrograman Python dan JavaScript itu sangat menyenangkan sekali hari ini';
const kata = kalimat.toLowerCase().split(' ');
const unik = [...new Set(kata)].filter((k) => k.length >= 3);
console.log('Jumlah kata unik (>= 3 huruf):', unik.length, '->', unik);
const terpanjang = unik.reduce((a, b) => (b.length > a.length ? b : a));
const terpendek = unik.reduce((a, b) => (b.length < a.length ? b : a));
console.log(`Kata terpanjang: ${terpanjang} (${terpanjang.length} huruf)`);
console.log(`Kata terpendek: ${terpendek} (${terpendek.length} huruf)`);
const terurutPanjang = [...unik].sort((a, b) => a.length - b.length);
const kalimatBaru = terurutPanjang.reverse().map((k) => k.toUpperCase()).join(' - ');
console.log('Kalimat baru:', kalimatBaru);

const nilai = [55, 78, 92, 88, 61, 95, 73];
const lulus = nilai.filter((n) => n >= 75);
const tertinggiKedua = [...nilai].sort((a, b) => b - a)[1];
console.log('Nilai lulus (>= 75):', lulus, '| Jumlah lulus:', lulus.length);
console.log('Nilai tertinggi kedua:', tertinggiKedua);

const assert = require('node:assert');
assert.strictEqual(unik.length, 11);
assert.strictEqual(terpanjang, 'menyenangkan');
assert.strictEqual(terpendek, 'dan');
assert.strictEqual(
  kalimatBaru,
  'MENYENANGKAN - PEMROGRAMAN - JAVASCRIPT - BELAJAR - SEKALI - SANGAT - PYTHON - HARI - INI - ITU - DAN'
);
assert.deepStrictEqual(lulus, [78, 92, 88, 95]);
assert.strictEqual(lulus.length, 4);
assert.strictEqual(tertinggiKedua, 92);
console.log('L33 Review 3 OK');
