import siswa, { batasLulus as batasMinimum } from "./dataKelas.js";
import { hitungRataRata, buatRingkasan } from "./analisis.js";
import assert from "node:assert";

const lulus = siswa
  .filter((s) => hitungRataRata(s) >= batasMinimum)
  .sort((a, b) => hitungRataRata(b) - hitungRataRata(a));
const [pertama, kedua] = lulus;
assert.strictEqual(pertama.nama, "Citra");
assert.strictEqual(kedua.nama, "Ani");
assert.strictEqual(lulus.length, 4);
console.log(lulus.map((s) => `${buatRingkasan(s)} rata-rata ${hitungRataRata(s).toFixed(1)}`).join("\n"));
// Kuis: destructuring bersarang + rename, variabel alamat tidak dibuat
const pengguna = { nama: "Rina", alamat: { kota: "Bandung", kodePos: "40115" } };
const { alamat: { kota: kotaTinggal } } = pengguna;
assert.strictEqual(kotaTinggal, "Bandung");
console.log("547 r2 PASS");
