// review2_test.js — Uji logika Daftar Tugas L20 Putaran 2 dengan stub DOM
// minimal (tanpa browser). Memuat review2_script.js yang sama dengan yang
// dipakai review2_tugas.html, menyimulasikan klik, lalu memeriksa
// penghitung, status selesai, hapus, dan filter.
// Jalankan: node --check review2_script.js && node review2_test.js
const fs = require("fs");
const path = require("path");

// ---- Stub DOM minimal ----
class Elemen {
  constructor(tag) {
    this.tagName = tag.toUpperCase();
    this.children = [];
    this.parent = null;
    this._kelas = new Set();
    this.dataset = {};
    this.value = "";
    this._text = "";
    this._listener = {};
    const diri = this;
    this.classList = {
      add: (...ks) => ks.forEach((k) => diri._kelas.add(k)),
      remove: (...ks) => ks.forEach((k) => diri._kelas.delete(k)),
      toggle: (k, force) => {
        if (force === undefined) {
          if (diri._kelas.has(k)) { diri._kelas.delete(k); return false; }
          diri._kelas.add(k); return true;
        }
        if (force) diri._kelas.add(k); else diri._kelas.delete(k);
        return force;
      },
      contains: (k) => diri._kelas.has(k),
    };
  }
  get className() { return [...this._kelas].join(" "); }
  set className(v) { this._kelas = new Set(String(v).split(/\s+/).filter(Boolean)); }
  get textContent() { return this._text; }
  set textContent(v) { this._text = String(v); }
  appendChild(el) { el.parent = this; this.children.push(el); return el; }
  remove() {
    if (!this.parent) return;
    this.parent.children = this.parent.children.filter((c) => c !== this);
    this.parent = null;
  }
  addEventListener(ev, fn) { (this._listener[ev] = this._listener[ev] || []).push(fn); }
  // Simulasikan klik pada elemen ini, dengan target klik tertentu
  // (untuk menguji event delegation: klik tombol anak, listener induk jalan).
  klik(target) {
    const t = target || this;
    (this._listener.click || []).forEach((fn) => fn({ target: t }));
  }
  closest(sel) {
    let el = this;
    while (el) {
      if (sel === "li" && el.tagName === "LI") return el;
      el = el.parent;
    }
    return null;
  }
  querySelectorAll(sel) {
    const hasil = [];
    const jalan = (el) => {
      for (const c of el.children) {
        if (sel === "li" && c.tagName === "LI") hasil.push(c);
        jalan(c);
      }
    };
    jalan(this);
    return hasil;
  }
}

const inputTugas = new Elemen("input");
const tombolTambah = new Elemen("button");
const daftar = new Elemen("ul");
const penghitung = new Elemen("p");
const peringatan = new Elemen("p");
const filterSemua = new Elemen("button");
const filterAktif = new Elemen("button");
const filterSelesai = new Elemen("button");
filterSemua.dataset.filter = "semua";
filterAktif.dataset.filter = "aktif";
filterSelesai.dataset.filter = "selesai";
filterSemua.classList.add("filter", "aktif");
filterAktif.classList.add("filter");
filterSelesai.classList.add("filter");

const perId = {
  "input-tugas": inputTugas,
  "tombol-tambah": tombolTambah,
  "daftar-tugas": daftar,
  penghitung,
  peringatan,
};

global.document = {
  querySelector: (sel) => perId[sel.slice(1)] || null,
  querySelectorAll: (sel) => (sel === ".filter"
    ? [filterSemua, filterAktif, filterSelesai]
    : []),
  createElement: (tag) => new Elemen(tag),
};

// Muat skrip asli yang dipakai halaman (review2_script.js).
const kode = fs.readFileSync(path.join(__dirname, "review2_script.js"), "utf8");
eval(kode);

let lolos = 0, gagal = 0;
function cek(nama, aktual, harap) {
  const ok = aktual === harap;
  if (ok) { lolos++; console.log("  LULUS  " + nama + ` (=${JSON.stringify(harap)})`); }
  else { gagal++; console.log(`  GAGAL  ${nama} — harap ${JSON.stringify(harap)}, dapat ${JSON.stringify(aktual)}`); }
}

const jumlahTugas = () => daftar.querySelectorAll("li").length;
const tugasKe = (i) => daftar.querySelectorAll("li")[i];
// anak li: [0]=span.teks, [1]=tombol Selesai, [2]=tombol Hapus
const klikSelesai = (i) => daftar.klik(tugasKe(i).children[1]);
const klikTeks = (i) => daftar.klik(tugasKe(i).children[0]);
const klikHapus = (i) => daftar.klik(tugasKe(i).children[2]);

console.log("== L20 Putaran 2: struktur halaman ==");
const html = fs.readFileSync(path.join(__dirname, "review2_tugas.html"), "utf8");
cek("HTML memuat review2_script.js",
  /<script[^>]*src="review2_script\.js"/.test(html), true);
cek("HTML punya input, tombol Tambah, daftar, penghitung, peringatan, 3 filter",
  ["#input-tugas", "#tombol-tambah", "#daftar-tugas", "#penghitung", "#peringatan"].every((id) =>
    html.includes(`id="${id.slice(1)}"`)) &&
  (html.match(/data-filter="(semua|aktif|selesai)"/g) || []).length === 3, true);

console.log("== L20 Putaran 2: tambah tugas & penghitung ==");
cek("awal: penghitung 0", penghitung.textContent, "0 tugas belum selesai");
inputTugas.value = "Belajar CSS";
tombolTambah.klik();
cek("tambah 'Belajar CSS' -> 1 tugas, penghitung 1",
  jumlahTugas() + "|" + penghitung.textContent, "1|1 tugas belum selesai");
cek("input dibersihkan setelah tambah", inputTugas.value, "");
inputTugas.value = "Beli susu";
tombolTambah.klik();
cek("tambah 'Beli susu' -> 2 tugas, penghitung 2",
  jumlahTugas() + "|" + penghitung.textContent, "2|2 tugas belum selesai");
inputTugas.value = "   ";
tombolTambah.klik();
cek("input kosong ditolak: tetap 2 tugas + peringatan muncul",
  jumlahTugas() + "|" + peringatan.textContent.includes("Tulis"), "2|true");

console.log("== L20 Putaran 2: selesai & hapus (event delegation) ==");
klikSelesai(0);
cek("klik Selesai tugas baru (delegation) -> selesai, penghitung 1",
  tugasKe(0).classList.contains("selesai") + "|" + penghitung.textContent, "true|1 tugas belum selesai");
klikTeks(1);
cek("klik teks tugas 2 -> selesai, penghitung 0",
  tugasKe(1).classList.contains("selesai") + "|" + penghitung.textContent, "true|0 tugas belum selesai");
klikSelesai(0);
cek("klik Selesai lagi tugas 1 -> batal selesai, penghitung 1",
  tugasKe(0).classList.contains("selesai") + "|" + penghitung.textContent, "false|1 tugas belum selesai");

console.log("== L20 Putaran 2: filter ==");
filterSelesai.klik();
cek("filter Selesai: tugas aktif tersembunyi, tugas selesai terlihat",
  tugasKe(0).classList.contains("tersembunyi") + "|" + tugasKe(1).classList.contains("tersembunyi"), "true|false");
filterAktif.klik();
cek("filter Aktif: tugas aktif terlihat, tugas selesai tersembunyi",
  tugasKe(0).classList.contains("tersembunyi") + "|" + tugasKe(1).classList.contains("tersembunyi"), "false|true");
filterSemua.klik();
cek("filter Semua: keduanya terlihat",
  tugasKe(0).classList.contains("tersembunyi") + "|" + tugasKe(1).classList.contains("tersembunyi"), "false|false");

console.log("== L20 Putaran 2: hapus & tugas baru setelah hapus ==");
klikHapus(1);
cek("hapus tugas 2 -> 1 tugas tersisa, penghitung 1",
  jumlahTugas() + "|" + penghitung.textContent, "1|1 tugas belum selesai");
klikHapus(0);
cek("hapus tugas 1 -> 0 tugas, penghitung 0",
  jumlahTugas() + "|" + penghitung.textContent, "0|0 tugas belum selesai");
inputTugas.value = "Baca buku";
tombolTambah.klik();
cek("tambah tugas baru setelah semua dihapus tetap berfungsi",
  jumlahTugas() + "|" + penghitung.textContent, "1|1 tugas belum selesai");
klikHapus(0);
cek("hapus tugas baru itu juga berfungsi (delegation)",
  jumlahTugas() + "|" + penghitung.textContent, "0|0 tugas belum selesai");

console.log(`\nHasil L20 Putaran 2: ${lolos} lulus, ${gagal} gagal`);
process.exit(gagal === 0 ? 0 : 1);
