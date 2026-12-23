// Review 432 r3 - test turun level (Arrange-Act-Assert) + estimasi waktu CI.
const assert = require("assert");

// Logika murni yang dulu hanya diuji lewat E2E UI:
function hargaTiket(hargaDasar, tanggal) {
  const hari = tanggal.getDay();               // 0=Minggu, 6=Sabtu
  const akhirPekan = hari === 0 || hari === 6;
  return akhirPekan ? Math.round(hargaDasar * 1.25) : hargaDasar;
}
function tanggalValid(tanggal, hariIni) {
  const a = new Date(tanggal); a.setHours(0, 0, 0, 0);
  const b = new Date(hariIni); b.setHours(0, 0, 0, 0);
  return a >= b;                               // hari ini masih valid (batas)
}

// Arrange
const sabtu = new Date(2026, 11, 19), senin = new Date(2026, 11, 21);
const hariIni = new Date(2026, 11, 18);
// Act + Assert (termasuk kasus batas)
assert.strictEqual(hargaTiket(100000, sabtu), 125000);
assert.strictEqual(hargaTiket(100000, senin), 100000);
assert.strictEqual(tanggalValid(hariIni, hariIni), true);        // batas: hari ini
assert.strictEqual(tanggalValid(new Date(2026, 11, 17), hariIni), false); // kemarin
console.log("unit test harga akhir pekan + validasi tanggal (batas hari ini): 4/4 lulus");

// Estimasi CI: sebelum 40 E2E x 2 mnt + 5 integrasi x 0,5 + 10 unit x 0,05
const sebelum = 40 * 2 + 5 * 0.5 + 10 * 0.05;
// sesudah: 2 E2E x 2 + 12 integrasi x 0,5 + 45 unit x 0,05
const sesudah = 2 * 2 + 12 * 0.5 + 45 * 0.05;
console.log(`estimasi CI sebelum=${sebelum.toFixed(1)} mnt sesudah=${sesudah.toFixed(2)} mnt`);
assert.ok(sesudah < sebelum / 5);
console.log("432 r3 OK");
