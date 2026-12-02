// r1_test.js — Uji logika DOM L20 dengan stub document minimal (tanpa browser).
// Skrip ini memuat r1_script.js (JS yang diekstrak dari r1_penghitung.html),
// menyimulasikan klik, lalu memeriksa angka, pesan, dan sapaan.
const fs = require("fs");
const path = require("path");

function buatElemen(id) {
  const el = {
    id,
    _text: id === "angka" ? "0" : "",
    value: "",
    _listener: {},
    addEventListener(event, fn) { (this._listener[event] = this._listener[event] || []).push(fn); },
    klik() { (this._listener.click || []).forEach((fn) => fn()); },
  };
  // Meniru DOM asli: textContent selalu string (angka di-coerce otomatis)
  Object.defineProperty(el, "textContent", {
    get() { return this._text; },
    set(v) { this._text = String(v); },
  });
  return el;
}

const elemen = {};
["angka", "pesan", "tombol-tambah", "tombol-kurang", "tombol-reset",
 "input-nama", "tombol-sapa", "sapaan"].forEach((id) => { elemen[id] = buatElemen(id); });

global.document = { querySelector: (sel) => elemen[sel.slice(1)] || null };

// Muat skrip asli dari r1_penghitung.html (dieksktrak ke r1_script.js)
const kode = fs.readFileSync(path.join(__dirname, "r1_script.js"), "utf8");
eval(kode);

let lolos = 0, gagal = 0;
function cek(nama, aktual, harap) {
  const ok = aktual === harap;
  if (ok) { lolos++; console.log("  LULUS  " + nama + ` (=${JSON.stringify(harap)})`); }
  else { gagal++; console.log(`  GAGAL  ${nama} — harap ${JSON.stringify(harap)}, dapat ${JSON.stringify(aktual)}`); }
}

console.log("== L20: uji logika penghitung ==");
cek("awal: angka 0", elemen["angka"].textContent, "0");
cek("awal: pesan kosong", elemen["pesan"].textContent, "");

elemen["tombol-tambah"].klik();
cek("1x Tambah -> 1", elemen["angka"].textContent, "1");
for (let i = 0; i < 9; i++) elemen["tombol-tambah"].klik();
cek("10x Tambah -> 10", elemen["angka"].textContent, "10");
cek("pesan muncul saat mencapai 10",
  elemen["pesan"].textContent.includes("10"), true);
elemen["tombol-tambah"].klik();
cek("11x Tambah -> 11, pesan tetap ada",
  elemen["pesan"].textContent.includes("10"), true);
elemen["tombol-kurang"].klik();
elemen["tombol-kurang"].klik();
cek("2x Kurang dari 11 -> 9", elemen["angka"].textContent, "9");
cek("pesan hilang di bawah 10", elemen["pesan"].textContent, "");
elemen["tombol-reset"].klik();
cek("Reset -> 0", elemen["angka"].textContent, "0");
cek("pesan kosong setelah reset", elemen["pesan"].textContent, "");
elemen["tombol-kurang"].klik();
cek("Kurang dari 0 -> -1 (tidak dibatasi)", elemen["angka"].textContent, "-1");
elemen["tombol-reset"].klik();

console.log("== L20: uji sapaan ==");
elemen["input-nama"].value = "Brio";
elemen["tombol-sapa"].klik();
cek("Sapa 'Brio' -> 'Halo, Brio!'", elemen["sapaan"].textContent, "Halo, Brio!");
elemen["input-nama"].value = "  Melatix  ";
elemen["tombol-sapa"].klik();
cek("nama dengan spasi di-trim", elemen["sapaan"].textContent, "Halo, Melatix!");
elemen["input-nama"].value = "   ";
elemen["tombol-sapa"].klik();
cek("nama kosong -> minta isi nama",
  elemen["sapaan"].textContent.includes("Tulis namamu"), true);

console.log(`\nHasil L20: ${lolos} lulus, ${gagal} gagal`);
process.exit(gagal === 0 ? 0 : 1);
