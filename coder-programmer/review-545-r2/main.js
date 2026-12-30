function rapikanDaftarNama(teks) {
  const terlihat = new Set();
  const daftar = [];
  for (const mentah of teks.split(",")) {
    const bersih = mentah.trim().split(/\s+/).filter(Boolean)
      .map(k => k[0].toUpperCase() + k.slice(1).toLowerCase()).join(" ");
    if (!bersih) continue;
    const kunci = bersih.toLowerCase();
    if (terlihat.has(kunci)) continue;
    terlihat.add(kunci);
    daftar.push(bersih);
  }
  return { daftar, jumlah: daftar.length, teks: daftar.join("; ") };
}
const assert = require("node:assert");
assert.deepStrictEqual(
  rapikanDaftarNama("  budi SANTOSO, ani,, BUDI santoso, Citra ,  ani  "),
  { daftar: ["Budi Santoso", "Ani", "Citra"], jumlah: 3, teks: "Budi Santoso; Ani; Citra" });
assert.deepStrictEqual(rapikanDaftarNama(""), { daftar: [], jumlah: 0, teks: "" });
assert.deepStrictEqual(rapikanDaftarNama(" , , "), { daftar: [], jumlah: 0, teks: "" });
// Kuis: split(';') -> trim -> filter buang string kosong dari ';;' -> join
const hasil = "  kucing; anjing;; burung ".split(";").map(s => s.trim()).filter(s => s.length > 0).join(" | ");
assert.strictEqual(hasil, "kucing | anjing | burung");
console.log("545 r2 PASS", hasil);
