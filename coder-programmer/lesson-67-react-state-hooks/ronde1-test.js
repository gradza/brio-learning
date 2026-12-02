// L67 Ronde 1 — uji logika state DaftarBelanja di Node (simulasi useState/useEffect)
const assert = require('assert');
let items = [
  { id: 1, nama: 'Susu', dibeli: false },
  { id: 2, nama: 'Roti', dibeli: false },
  { id: 3, nama: 'Telur', dibeli: true },
];
const hitungBelum = () => items.filter((i) => !i.dibeli).length; // = useEffect
assert.strictEqual(hitungBelum(), 2);
items = [...items, { id: 4, nama: 'Kopi', dibeli: false }]; // tambah
assert.strictEqual(hitungBelum(), 3);
items = items.map((i) => (i.id === 1 ? { ...i, dibeli: true } : i)); // tandai dibeli
assert.strictEqual(hitungBelum(), 2);
items = items.filter((i) => i.id !== 2); // hapus Roti
assert.strictEqual(items.length, 3);
assert.strictEqual(hitungBelum(), 1);
console.log('State akhir:', JSON.stringify(items));
console.log('Belum dibeli (useEffect):', hitungBelum());
console.log('PASS Ronde 1: tambah/hapus/tandai + useEffect hitung belum dibeli benar.');
