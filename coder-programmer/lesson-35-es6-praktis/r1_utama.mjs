// L35 — ES6+ Praktis (Web Frontend): file utama (module)
// Latihan Space: ubah 3 fungsi biasa jadi arrow function, destructuring nama+email
// dari objek pengguna, pecah kode jadi dua file module (r1_util.js + file ini).
import { tambah, kali, sapa, kuadrat } from './r1_util.js';

const pengguna = { nama: 'Ani', email: '[EMAIL-REDACTED]', umur: 20, kota: 'Bandung' };
const { nama, email } = pengguna; // destructuring objek

console.log(sapa(nama));
console.log('Nama:', nama, '| Email:', email);
console.log('tambah(2, 3) =', tambah(2, 3));
console.log('kali(4, 5) =', kali(4, 5));
console.log('kuadrat(7) =', kuadrat(7));

// Destructuring array + spread
const angka = [1, 2, 3];
const [pertama, kedua] = angka;
const angkaBaru = [...angka, 4];
console.log('pertama:', pertama, '| kedua:', kedua, '| spread:', angkaBaru);

import assert from 'node:assert';
assert.strictEqual(tambah(2, 3), 5);
assert.strictEqual(kali(4, 5), 20);
assert.strictEqual(kuadrat(7), 49);
assert.strictEqual(nama, 'Ani');
assert.strictEqual(email, '[EMAIL-REDACTED]');
assert.deepStrictEqual(angkaBaru, [1, 2, 3, 4]);
console.log('L35 OK: arrow function + destructuring + module lolos');
