// L33 — Array dan Manipulasi String (Fondasi & Algoritma)
// Latihan Space: 5 nama teman, nama terpanjang, urut alfabet, gabung dengan join,
// rata-rata dari array nilai [70, 85, 90, 65, 100].
const teman = ['Sari', 'Budi', 'Citra', 'Andi Wijaya', 'Dewi'];

const namaTerpanjang = teman.reduce((a, b) => (a.length >= b.length ? a : b));
const terurut = [...teman].sort((a, b) => a.localeCompare(b, 'id'));
const kalimat = terurut.join(', ');
const nilai = [70, 85, 90, 65, 100];
const rataRata = nilai.reduce((a, b) => a + b, 0) / nilai.length;

console.log('Teman:', teman);
console.log('Nama terpanjang:', namaTerpanjang);
console.log('Terurut alfabet:', terurut);
console.log('Kalimat:', `Teman-teman saya: ${kalimat}.`);
console.log('Rata-rata nilai:', rataRata);

// Verifikasi (assert, gagal -> exit 1)
const assert = require('node:assert');
assert.strictEqual(namaTerpanjang, 'Andi Wijaya');
assert.deepStrictEqual(terurut, ['Andi Wijaya', 'Budi', 'Citra', 'Dewi', 'Sari']);
assert.strictEqual(kalimat, 'Andi Wijaya, Budi, Citra, Dewi, Sari');
assert.strictEqual(rataRata, 82);
console.log('L33 OK: semua pemeriksaan lolos');
