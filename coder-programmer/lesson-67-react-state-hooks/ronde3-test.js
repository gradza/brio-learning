// L67 Ronde 3 — latihan BARU: simulasi "persistensi" (localStorage) + hitung total & progres
const assert = require('assert');
const fs = require('fs');
const DB = 'L67-react-state-hooks/db-ronde3.json';
// simulasi localStorage dengan file (state awal dimuat, tiap setItems disimpan)
let items = [{ id: 1, nama: 'Susu', dibeli: false }];
const simpan = () => fs.writeFileSync(DB, JSON.stringify(items));
const muat = () => { items = JSON.parse(fs.readFileSync(DB, 'utf8')); };
simpan(); items = []; muat(); // reload -> state pulih
assert.strictEqual(items.length, 1);
items = [...items, { id: 2, nama: 'Kopi', dibeli: false }, { id: 3, nama: 'Gula', dibeli: true }];
simpan(); muat();
const total = items.length, selesai = items.filter((i) => i.dibeli).length;
const progres = Math.round((selesai / total) * 100);
console.log(`Total ${total}, selesai ${selesai}, progres ${progres}%`);
assert.strictEqual(progres, 33);
console.log('PASS Ronde 3: state tersimpan & pulih (simulasi localStorage via file), progres 33% benar.');
