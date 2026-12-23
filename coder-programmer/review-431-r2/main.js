// Review 431 r2 - refactoring aman: test karakterisasi dulu, perilaku tidak berubah.
const assert = require("assert");

// --- kode lama (referensi karakterisasi) ---
function proses(u, t) {
  if (u != null) {
    if (t > 0) {
      let x = t * 0.1;
      if (t > 500000) x = t * 0.15;
      let y = t - x;
      return y + y * 0.11;
    } else return 0;
  } else return 0;
}

// --- 6 test karakterisasi: output persis dicatat sebelum refactoring ---
const kasus = [
  { u: null, t: 100000, harap: 0 },
  { u: "user", t: 0, harap: 0 },
  { u: "user", t: -1000, harap: 0 },
  { u: "user", t: 100000, harap: 99900 },
  { u: "user", t: 500000, harap: 499500 },
  { u: "user", t: 500001, harap: 471750.9435 },
];
for (const k of kasus) assert.strictEqual(proses(k.u, k.t), k.harap);
console.log("checkpoint 0: karakterisasi 6 kasus hijau pada kode lama");

// --- langkah (a)+(b)+(c): nama jelas, guard clause, ekstrak diskon, konstanta ---
const DISKON_STANDAR = 0.1, DISKON_BESAR = 0.15, AMBANG_DISKON_BESAR = 500000, PAJAK = 0.11;
function hitungDiskon(totalBelanja) {
  const tarif = totalBelanja > AMBANG_DISKON_BESAR ? DISKON_BESAR : DISKON_STANDAR;
  return totalBelanja * tarif;
}
function hitungTotalBayar(pengguna, totalBelanja) {
  if (pengguna == null) return 0;
  if (totalBelanja <= 0) return 0;
  const setelahDiskon = totalBelanja - hitungDiskon(totalBelanja);
  return setelahDiskon + setelahDiskon * PAJAK;
}
for (const k of kasus) {
  assert.strictEqual(hitungTotalBayar(k.u, k.t), k.harap);   // ekspektasi tidak diubah
  assert.strictEqual(hitungTotalBayar(k.u, k.t), proses(k.u, k.t));
}
console.log("checkpoint akhir: 6 kasus tetap hijau, batas 500000/500001 persis sama");
console.log("431 r2 OK");
