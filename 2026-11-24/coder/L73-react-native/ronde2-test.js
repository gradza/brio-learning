// L73 Ronde 2 — latihan BARU: daftar postingan profil + like per post (state list)
const assert = require('assert');
let posts = [
  { id: 1, teks: 'Hari pertama belajar React Native', suka: 12, disukai: false },
  { id: 2, teks: 'Selesai 16 pelajaran hari ini', suka: 30, disukai: false },
];
const toggleSuka = (id) => {
  posts = posts.map((p) => (p.id === id ? { ...p, disukai: !p.disukai, suka: p.suka + (p.disukai ? -1 : 1) } : p));
};
toggleSuka(1);
assert.strictEqual(posts[0].suka, 13); assert.strictEqual(posts[0].disukai, true);
toggleSuka(1);
assert.strictEqual(posts[0].suka, 12); assert.strictEqual(posts[0].disukai, false);
const totalSuka = posts.reduce((s, p) => s + p.suka, 0);
assert.strictEqual(totalSuka, 42);
console.log('Like post 1: 12 -> 13 -> 12; total suka semua post = 42.');
console.log('PASS Ronde 2: state list postingan + toggle like benar.');
