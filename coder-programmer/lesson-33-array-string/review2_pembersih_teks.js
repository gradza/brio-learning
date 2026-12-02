// L33 Review 2 — "Pembersih Data dan Analisis Teks"
// 1) Kalimat -> huruf kecil, split(' '), hitung 'array', kata unik (tanpa duplikat & koma).
// 2) Ganti 'string' -> 'teks', gabung join(' '), tampilkan kalimat baru + jumlah kata.
// 3) Harga [12000, 45000, 8000, 30000, 25000, 50000]: termahal/termurah, total,
//    filter > 20000, urut termurah->termahal, gabung ' - '.
const kalimat = 'Belajar ARRAY dan String itu seru, array menyimpan banyak data dan string mengolah teks';
const kata = kalimat.toLowerCase().split(' ');
const jumlahArray = kata.filter((k) => k === 'array').length;
const bersih = kata.map((k) => k.replace(/,/g, ''));
const unik = [...new Set(bersih)];
console.log('Kata:', kata);
console.log("Kata 'array' muncul:", jumlahArray, 'kali');
console.log('Jumlah kata unik (tanpa duplikat & koma):', unik.length, '->', unik);

const kataBaru = kata.map((k) => (k === 'string' ? 'teks' : k));
const kalimatBaru = kataBaru.join(' ');
console.log('Kalimat baru:', kalimatBaru);
console.log('Jumlah kata kalimat baru:', kataBaru.length);

const harga = [12000, 45000, 8000, 30000, 25000, 50000];
const termahal = Math.max(...harga);
const termurah = Math.min(...harga);
const total = harga.reduce((a, b) => a + b, 0);
const diAtas20rb = harga.filter((h) => h > 20000);
const terurut = [...harga].sort((a, b) => a - b);
console.log('Termahal:', termahal, '| Termurah:', termurah, '| Total:', total);
console.log('Di atas 20000:', diAtas20rb);
console.log('Terurut:', terurut.join(' - '));

const assert = require('node:assert');
assert.strictEqual(jumlahArray, 2);
assert.strictEqual(unik.length, 11);
assert.strictEqual(kalimatBaru, 'belajar array dan teks itu seru, array menyimpan banyak data dan teks mengolah teks');
assert.strictEqual(kataBaru.length, 14);
assert.strictEqual(termahal, 50000);
assert.strictEqual(termurah, 8000);
assert.strictEqual(total, 170000);
assert.deepStrictEqual(diAtas20rb, [45000, 30000, 25000, 50000]);
assert.strictEqual(terurut.join(' - '), '8000 - 12000 - 25000 - 30000 - 45000 - 50000');
console.log('L33 Review 2 OK');
