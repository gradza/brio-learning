// review2_verifikasi.js — Verifikasi L19 Putaran 2 (struktur HTML + aturan CSS),
// dijalankan dengan: node review2_verifikasi.js
// Catatan jujur: skrip ini memeriksa aturan CSS/struktur secara statis.
// Uji visual di lebar 360/768/1024/1280px tetap perlu dilakukan manual
// dengan mengubah lebar browser, karena Node tidak me-render halaman.
const fs = require("fs");
const path = require("path");

const dir = __dirname;
const html = fs.readFileSync(path.join(dir, "review2_blog.html"), "utf8");
const css = fs.readFileSync(path.join(dir, "review2_gaya.css"), "utf8");

let lolos = 0, gagal = 0;
function cek(nama, ok, detail = "") {
  if (ok) { lolos++; console.log("  LULUS  " + nama); }
  else { gagal++; console.log("  GAGAL  " + nama + (detail ? " — " + detail : "")); }
}

// Potong CSS per breakpoint agar aturan diuji di blok yang benar.
const i768 = css.indexOf("@media (min-width: 768px)");
const i1024 = css.indexOf("@media (min-width: 1024px)");
const blok768 = i768 === -1 ? "" : css.slice(i768, i1024 === -1 ? undefined : i1024);
const blok1024 = i1024 === -1 ? "" : css.slice(i1024);
const cssDasar = css.slice(0, i768 === -1 ? undefined : i768);

console.log("== L19 Putaran 2: review2_blog.html ==");
cek("meta viewport ada (width=device-width, initial-scale=1)",
  /<meta[^>]*name="viewport"[^>]*content="width=device-width,\s*initial-scale=1/.test(html));
cek("menghubungkan review2_gaya.css",
  /<link[^>]*href="review2_gaya\.css"/.test(html));
cek("header berisi logo dan nav",
  /<header[^>]*class="site-header">[\s\S]*?<a[^>]*class="logo"[\s\S]*?<nav[^>]*class="nav-utama"/.test(html));
cek("nav punya 4 tautan",
  (html.match(/<nav[^>]*class="nav-utama"[^>]*>[\s\S]*?<\/nav>/) || [""])[0].match(/<a /g)?.length === 4,
  "ditemukan " + (((html.match(/<nav[^>]*class="nav-utama"[^>]*>[\s\S]*?<\/nav>/) || [""])[0].match(/<a /g) || []).length));
cek("main berisi satu article dan satu aside (sidebar)",
  /<main[^>]*class="layout-utama">[\s\S]*?<article[^>]*class="artikel">/.test(html) &&
  /<main[^>]*class="layout-utama">[\s\S]*?<aside[^>]*class="sidebar">/.test(html));
cek("artikel punya h1",
  /<article[^>]*class="artikel">[\s\S]*?<h1>/.test(html));
cek("gambar hero ada (class hero, ada alt)",
  /<img[^>]*class="hero"[^>]*alt="[^"]+"/.test(html));
cek("sidebar berisi profil penulis",
  /<aside[^>]*class="sidebar">[\s\S]*?class="profil-penulis"[\s\S]*?Tentang Penulis/.test(html));
cek("sidebar berisi daftar artikel populer (4 item)",
  (html.match(/<section[^>]*class="artikel-populer">[\s\S]*?<\/section>/) || [""])[0].match(/<li>/g)?.length === 4,
  "ditemukan " + (((html.match(/<section[^>]*class="artikel-populer">[\s\S]*?<\/section>/) || [""])[0].match(/<li>/g) || []).length));
cek("urutan HTML: artikel sebelum sidebar (tanpa ubah urutan di HTML)",
  html.indexOf('<article class="artikel">') !== -1 &&
  html.indexOf('<article class="artikel">') < html.indexOf('<aside class="sidebar">'));
cek("tag struktural seimbang (html/head/body/header/main/aside/footer)",
  ["html", "head", "body", "header", "main", "aside", "footer"].every((tag) => {
    const buka = (html.match(new RegExp("<" + tag + "(\\s|>)", "g")) || []).length;
    const tutup = (html.match(new RegExp("</" + tag + ">", "g")) || []).length;
    return buka === tutup && buka >= 1;
  }));

console.log("== L19 Putaran 2: review2_gaya.css ==");
cek("kurung kurawal CSS seimbang",
  (css.match(/{/g) || []).length === (css.match(/}/g) || []).length);
cek("hanya media query min-width (tidak ada max-width)",
  !/max-width\s*:/.test(css.replace(/max-width:\s*100%/g, "")) || !/@media[^{]*max-width/.test(css),
  "cek: tidak ada @media (max-width...)");
cek("breakpoint terurut kecil ke besar (768px sebelum 1024px)",
  i768 !== -1 && i1024 !== -1 && i768 < i1024);
cek("layout dasar satu kolom (grid-template-columns: 1fr)",
  /\.layout-utama\s*{[^}]*grid-template-columns:\s*1fr;/.test(cssDasar));
cek("nav dasar menumpuk vertikal (flex-direction: column)",
  /\.nav-utama\s*{[^}]*flex-direction:\s*column;/.test(cssDasar));
cek("768px: header jadi baris + nav horizontal (flex-direction: row)",
  /\.site-header\s*{[^}]*flex-direction:\s*row;/.test(blok768) &&
  /\.nav-utama\s*{[^}]*flex-direction:\s*row;/.test(blok768));
cek("1024px: dua kolom artikel 2fr + sidebar 1fr dengan gap",
  /\.layout-utama\s*{[^}]*grid-template-columns:\s*2fr 1fr;/.test(blok1024) &&
  /\.layout-utama\s*{[^}]*gap:\s*2\.5rem;/.test(blok1024));
cek("judul artikel fluid clamp(1.75rem, 5vw, 3rem)",
  /\.artikel h1\s*{[^}]*font-size:\s*clamp\(1\.75rem,\s*5vw,\s*3rem\);/.test(css));
cek("gambar hero max-width: 100% dan height: auto",
  /\.hero\s*{[^}]*max-width:\s*100%;[^}]*height:\s*auto;/.test(css));

console.log(`\nHasil L19 Putaran 2: ${lolos} lulus, ${gagal} gagal`);
process.exit(gagal === 0 ? 0 : 1);
