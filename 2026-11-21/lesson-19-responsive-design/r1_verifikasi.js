// r1_verifikasi.js — Verifikasi L19 (struktur HTML + aturan CSS), dijalankan dengan node.
const fs = require("fs");
const path = require("path");

const dir = __dirname;
const html = fs.readFileSync(path.join(dir, "r1_produk.html"), "utf8");
const css = fs.readFileSync(path.join(dir, "r1_gaya.css"), "utf8");

let lolos = 0, gagal = 0;
function cek(nama, ok, detail = "") {
  if (ok) { lolos++; console.log("  LULUS  " + nama); }
  else { gagal++; console.log("  GAGAL  " + nama + (detail ? " — " + detail : "")); }
}

console.log("== L19: r1_produk.html ==");
cek("meta viewport ada (width=device-width, initial-scale=1)",
  /<meta[^>]*name="viewport"[^>]*content="width=device-width,\s*initial-scale=1/.test(html));
cek("menghubungkan r1_gaya.css",
  /<link[^>]*href="r1_gaya\.css"/.test(html));
cek("tepat 6 kartu produk (article.card)",
  (html.match(/<article class="card">/g) || []).length === 6,
  "ditemukan " + ((html.match(/<article class="card">/g) || []).length));
cek("setiap kartu punya img + h2 + harga + tombol",
  (html.match(/<article class="card">[\s\S]*?<img[^>]+>[\s\S]*?<h2>[\s\S]*?<p class="harga">[\s\S]*?<button/g) || []).length === 6);
// Keseimbangan tag struktural
for (const tag of ["html", "head", "body", "main", "header", "footer"]) {
  const buka = (html.match(new RegExp("<" + tag + "(\\s|>)", "g")) || []).length;
  const tutup = (html.match(new RegExp("</" + tag + ">", "g")) || []).length;
  cek(`tag <${tag}> seimbang (${buka} buka / ${tutup} tutup)`, buka === tutup && buka >= 1);
}
const artBuka = (html.match(/<article/g) || []).length;
const artTutup = (html.match(/<\/article>/g) || []).length;
cek(`tag <article> seimbang (${artBuka} buka / ${artTutup} tutup)`, artBuka === artTutup && artBuka === 6);

console.log("== L19: r1_gaya.css ==");
cek("kurung kurawal CSS seimbang",
  (css.match(/{/g) || []).length === (css.match(/}/g) || []).length);
cek("grid dasar satu kolom (grid-template-columns: 1fr)",
  /\.container\s*{[^}]*grid-template-columns:\s*1fr;/.test(css));
cek("media query 768px -> dua kolom (1fr 1fr)",
  /@media\s*\(\s*min-width:\s*768px\s*\)\s*{[^}]*grid-template-columns:\s*1fr 1fr;/.test(css));
cek("media query 1024px -> tiga kolom (repeat(3, 1fr))",
  /@media\s*\(\s*min-width:\s*1024px\s*\)\s*{[^}]*grid-template-columns:\s*repeat\(3,\s*1fr\);/.test(css));
cek("gambar memakai max-width: 100%",
  /\.card img\s*{[^}]*max-width:\s*100%;/.test(css));
cek("tombol min-height 44px (target sentuh)",
  /\.card button\s*{[^}]*min-height:\s*44px;/.test(css));

console.log(`\nHasil L19: ${lolos} lulus, ${gagal} gagal`);
process.exit(gagal === 0 ? 0 : 1);
