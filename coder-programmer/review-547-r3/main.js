import peserta from "./data.js";
import { ambilPesertaLulus, buatRingkasan } from "./analisis.js";
import assert from "node:assert";

const lulus = ambilPesertaLulus(peserta);
console.log(lulus.map((p) => `${p.nama} (${p.jalur}) ${p.rataRata.toFixed(1)}`).join("\n"));
console.log(buatRingkasan({ peserta }));
assert.strictEqual(lulus.length, 4);
assert.strictEqual(ambilPesertaLulus(peserta, 90).length, 1); // batas diubah, hasil beda
assert.strictEqual(buatRingkasan({ peserta }).batas, 75);     // default bekerja
// Kuis: arrow function mewarisi this dari method
const tim = { nama: "Frontend", anggota: ["Rani", "Bima"],
  tampilkan() { return this.anggota.map((a) => `${a} - ${this.nama}`); } };
assert.deepStrictEqual(tim.tampilkan(), ["Rani - Frontend", "Bima - Frontend"]);
console.log("547 r3 PASS");
