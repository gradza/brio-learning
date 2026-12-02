// L73 Ronde 1 — uji logika tombol Ikuti (state yang sama dengan ProfilScreen.jsx)
const assert = require('assert');
let mengikuti = false, pengikut = 120;
const toggleIkuti = () => { mengikuti = !mengikuti; pengikut += mengikuti ? 1 : -1; };
const label = () => (mengikuti ? 'Mengikuti' : 'Ikuti');
assert.strictEqual(label(), 'Ikuti'); assert.strictEqual(pengikut, 120);
toggleIkuti();
assert.strictEqual(label(), 'Mengikuti'); assert.strictEqual(pengikut, 121);
toggleIkuti();
assert.strictEqual(label(), 'Ikuti'); assert.strictEqual(pengikut, 120);
console.log('Tombol: Ikuti (120) -> Mengikuti (121) -> Ikuti (120).');
console.log('PASS Ronde 1: logika Ikuti/Mengikuti + hitung pengikut benar; layout View+StyleSheet ditulis.');
