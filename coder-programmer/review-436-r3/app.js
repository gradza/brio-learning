"use strict";
// Sanitizer allowlist kecil buatan sendiri (pengganti jujur: DOMPurify TIDAK
// terinstal di lingkungan ini, jadi tidak diklaim dipakai). Hanya tag <b> dan
// <i> tanpa atribut yang dipertahankan; tag lain dibuang, teks di-escape.
// Pendekatan parsing token sederhana ini cukup untuk latihan, tetapi untuk
// produksi gunakan DOMPurify yang teruji terhadap mutasi DOM (mXSS).
const TAG_DIIZINKAN = new Set(["b", "i"]);

function escapeTeks(teks) {
  return teks.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function sanitizeKomentar(input) {
  const token = /<!--[\s\S]*?-->|<[^>]*>|[^<]+/g;
  let hasil = "";
  for (const cocok of String(input).matchAll(token)) {
    const potong = cocok[0];
    if (!potong.startsWith("<")) { hasil += escapeTeks(potong); continue; }
    const m = potong.match(/^<\s*(\/?)\s*([a-zA-Z][a-zA-Z0-9]*)/);
    if (!m) continue;                       // komentar/doctype/tag rusak: buang
    const nama = m[2].toLowerCase();
    if (TAG_DIIZINKAN.has(nama)) {
      hasil += m[1] ? "</" + nama + ">" : "<" + nama + ">";  // tanpa atribut
    }
    // Tag lain (svg, a, script, ...) dibuang; isi teksnya tetap diproses.
  }
  return hasil;
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { sanitizeKomentar };
}
if (typeof document !== "undefined") {
  document.getElementById("kirim").addEventListener("click", () => {
    const mentah = document.getElementById("masukan").value;
    const p = document.createElement("p");
    p.innerHTML = sanitizeKomentar(mentah);  // hanya b/i tanpa atribut lolos
    document.getElementById("komentar").appendChild(p);
  });
}
