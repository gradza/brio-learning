// L73 Ronde 3 — latihan BARU: navigasi 2 layar (Profil <-> Pengaturan) sebagai state machine
const assert = require('assert');
let layar = 'Profil';
const history = ['Profil'];
const navigasi = (tujuan) => { layar = tujuan; history.push(tujuan); };
const kembali = () => { if (history.length > 1) { history.pop(); layar = history[history.length - 1]; } };
navigasi('Pengaturan');
assert.strictEqual(layar, 'Pengaturan');
navigasi('Profil');
assert.deepStrictEqual(history, ['Profil', 'Pengaturan', 'Profil']);
kembali();
assert.strictEqual(layar, 'Pengaturan');
kembali();
assert.strictEqual(layar, 'Profil');
console.log('Navigasi: Profil -> Pengaturan -> Profil -> kembali -> Pengaturan -> kembali -> Profil.');
console.log('PASS Ronde 3: stack navigasi 2 layar benar.');
