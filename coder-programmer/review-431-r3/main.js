// Review 431 r3 - refactor label() tanpa mengubah output, termasuk keanehannya.
const assert = require("assert");

// --- kode lama ---
function label(t) {
  if (t.aktif) {
    if (t.skor >= 80) return 'Prioritas: ' + t.nama.toUpperCase();
    else if (t.skor >= 50) return 'Standar: ' + t.nama.toUpperCase();
    else return 'Rendah: ' + t.nama.toUpperCase();
  } else {
    return 'Nonaktif: ' + t.nama.toUpperCase();
  }
}

// --- test karakterisasi >=6 kasus (sebelum menyentuh fungsi) ---
const kasus = [
  { t: { aktif: true, skor: 49, nama: "budi" }, harap: "Rendah: BUDI" },
  { t: { aktif: true, skor: 50, nama: "budi" }, harap: "Standar: BUDI" },
  { t: { aktif: true, skor: 79, nama: "budi" }, harap: "Standar: BUDI" },
  { t: { aktif: true, skor: 80, nama: "budi" }, harap: "Prioritas: BUDI" },
  { t: { aktif: false, skor: 95, nama: "budi" }, harap: "Nonaktif: BUDI" },
  { t: { aktif: true, skor: 80, nama: "BuDi SaNtOsO" }, harap: "Prioritas: BUDI SANTOSO" },
  { t: { aktif: false, skor: 10, nama: "ani" }, harap: "Nonaktif: ANI" },
];
for (const k of kasus) assert.strictEqual(label(k.t), k.harap);
console.log("langkah 0: karakterisasi 7 kasus hijau");

// --- (a) nama jelas, (b) ekstrak toUpperCase, (c) guard clause nonaktif ---
function namaTampil(pengguna) { return pengguna.nama.toUpperCase(); }
function labelPengguna(pengguna) {
  if (!pengguna.aktif) return "Nonaktif: " + namaTampil(pengguna);
  if (pengguna.skor >= 80) return "Prioritas: " + namaTampil(pengguna);
  if (pengguna.skor >= 50) return "Standar: " + namaTampil(pengguna);
  return "Rendah: " + namaTampil(pengguna);
}
for (const k of kasus) {
  assert.strictEqual(labelPengguna(k.t), k.harap);      // test tidak diubah
  assert.strictEqual(labelPengguna(k.t), label(k.t));
}
console.log("langkah a+b+c: 7 kasus tetap hijau, batas 49/50/79/80 persis");
console.log("431 r3 OK");
