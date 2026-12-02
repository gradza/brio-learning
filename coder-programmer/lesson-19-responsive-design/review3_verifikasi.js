// review3_verifikasi.js — Verifikasi L19 Putaran 3 (struktur HTML + aturan CSS),
// dijalankan dengan: node review3_verifikasi.js
// Catatan jujur: skrip ini memeriksa aturan CSS/struktur secara statis.
// Uji visual di lebar 360/768/1024/1280px (tidak ada scroll horizontal,
// teks tidak terpotong, layout berubah mulus) tetap perlu dilakukan manual
// dengan mengubah lebar browser, karena Node tidak me-render halaman.
const fs = require("fs");
const path = require("path");

const dir = __dirname;
const html = fs.readFileSync(path.join(dir, "review3_blog.html"), "utf8");
const css = fs.readFileSync(path.join(dir, "review3_gaya.css"), "utf8");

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

console.log("== L19 Putaran 3: review3_blog.html ==");
cek("meta viewport ada (width=device-width, initial-scale=1)",
  /<meta[^>]*name="viewport"[^>]*content="width=device-width,\s*initial-scale=1/.test(html));
cek("menghubungkan review3_gaya.css",
  /<link[^>]*href="review3_gaya\.css"/.test(html));
cek("header berisi logo dan nav",
  /<header[^>]*class="site-header">[\s\S]*?<a[^>]*class="logo"[\s\S]*?<nav[^>]*class="nav-utama"/.test(html));
const navHtml = (html.match(/<nav[^>]*class="nav-utama"[^>]*>[\s\S]*?<\/nav>/) || [""])[0];
const navTautan = (navHtml.match(/<a[^>]*>([^<]+)<\/a>/g) || []).map((a) => a.replace(/<[^>]+>/g, ""));
cek("nav punya 4 tautan: Beranda, Artikel, Tentang, Kontak",
  navTautan.length === 4 &&
  ["Beranda", "Artikel", "Tentang", "Kontak"].every((t) => navTautan.includes(t)),
  "ditemukan: " + navTautan.join(", "));
cek("hero: artikel utama punya h1 + gambar hero (class hero, ada alt)",
  /<article[^>]*class="artikel">[\s\S]*?<h1>/.test(html) &&
  /<img[^>]*class="hero"[^>]*alt="[^"]+"/.test(html));
cek("main berisi satu article dan satu aside (sidebar)",
  /<main[^>]*class="layout-utama">[\s\S]*?<article[^>]*class="artikel">/.test(html) &&
  /<main[^>]*class="layout-utama">[\s\S]*?<aside[^>]*class="sidebar">/.test(html));
cek("sidebar berisi form newsletter (form + input email + tombol submit)",
  /<aside[^>]*class="sidebar">[\s\S]*?<form[^>]*class="form-newsletter"[\s\S]*?<input[^>]*type="email"[^>]*>[\s\S]*?<button[^>]*type="submit"/.test(html));
cek("sidebar berisi daftar artikel populer (5 item)",
  (html.match(/<section[^>]*class="artikel-populer">[\s\S]*?<\/section>/) || [""])[0].match(/<li>/g)?.length === 5,
  "ditemukan " + (((html.match(/<section[^>]*class="artikel-populer">[\s\S]*?<\/section>/) || [""])[0].match(/<li>/g) || []).length));
cek("bagian artikel terkait berisi tepat 3 artikel, masing-masing punya gambar + h3",
  (html.match(/<article[^>]*class="kartu-terkait">/g) || []).length === 3 &&
  (html.match(/<article[^>]*class="kartu-terkait">[\s\S]*?<img[^>]*alt="[^"]+"[\s\S]*?<h3>/g) || []).length === 3,
  "ditemukan " + (html.match(/<article[^>]*class="kartu-terkait">/g) || []).length + " kartu");
cek("ada footer",
  /<footer[^>]*class="site-footer">/.test(html));
cek("urutan HTML: artikel sebelum sidebar",
  html.indexOf('<article class="artikel">') !== -1 &&
  html.indexOf('<article class="artikel">') < html.indexOf('<aside class="sidebar">'));
cek("tag struktural seimbang (html/head/body/header/main/aside/footer/section)",
  ["html", "head", "body", "header", "main", "aside", "footer", "section"].every((tag) => {
    const buka = (html.match(new RegExp("<" + tag + "(\\s|>)", "g")) || []).length;
    const tutup = (html.match(new RegExp("</" + tag + ">", "g")) || []).length;
    return buka === tutup && buka >= 1;
  }));

console.log("== L19 Putaran 3: review3_gaya.css ==");
cek("kurung kurawal CSS seimbang",
  (css.match(/{/g) || []).length === (css.match(/}/g) || []).length);
cek("hanya media query min-width (tidak ada @media max-width)",
  !/@media[^{]*max-width/.test(css));
cek("breakpoint terurut kecil ke besar (768px sebelum 1024px)",
  i768 !== -1 && i1024 !== -1 && i768 < i1024);
cek("layout dasar satu kolom (grid-template-columns: 1fr) di .layout-utama dan .grid-terkait",
  /\.layout-utama\s*{[^}]*grid-template-columns:\s*1fr;/.test(cssDasar) &&
  /\.grid-terkait\s*{[^}]*grid-template-columns:\s*1fr;/.test(cssDasar));
cek("nav dasar menumpuk vertikal (flex-direction: column)",
  /\.nav-utama\s*{[^}]*flex-direction:\s*column;/.test(cssDasar));
cek("header dasar menumpuk vertikal (flex-direction: column)",
  /\.site-header\s*{[^}]*flex-direction:\s*column;/.test(cssDasar));
cek("768px: header jadi baris + nav horizontal (flex-direction: row)",
  /\.site-header\s*{[^}]*flex-direction:\s*row;/.test(blok768) &&
  /\.nav-utama\s*{[^}]*flex-direction:\s*row;/.test(blok768));
cek("768px: artikel terkait grid cair repeat(auto-fit, minmax(240px, 1fr))",
  /\.grid-terkait\s*{[^}]*grid-template-columns:\s*repeat\(auto-fit,\s*minmax\(240px,\s*1fr\)\);/.test(blok768));
cek("1024px: dua kolom konten 2fr + sidebar 1fr dengan gap",
  /\.layout-utama\s*{[^}]*grid-template-columns:\s*2fr 1fr;/.test(blok1024) &&
  /\.layout-utama\s*{[^}]*gap:\s*2\.5rem;/.test(blok1024));
cek("judul hero fluid clamp(1.75rem, 5vw, 3rem)",
  /\.artikel h1\s*{[^}]*font-size:\s*clamp\(1\.75rem,\s*5vw,\s*3rem\);/.test(css));
cek("semua gambar max-width: 100% dan height: auto (aturan umum + .hero + .kartu-terkait img)",
  /img\s*{[^}]*max-width:\s*100%;[^}]*height:\s*auto;/.test(css) &&
  /\.hero\s*{[^}]*max-width:\s*100%;[^}]*height:\s*auto;/.test(css) &&
  /\.kartu-terkait img\s*{[^}]*max-width:\s*100%;[^}]*height:\s*auto;/.test(css));
cek("tidak ada lebar tetap kaku (width: ...px) yang bisa memaksa scroll horizontal",
  !/(^|\s)width:\s*\d+px/.test(css.replace(/max-width:\s*100%/g, "")),
  "cek: tidak ada deklarasi width: Npx");

console.log(`\nHasil L19 Putaran 3: ${lolos} lulus, ${gagal} gagal`);
process.exit(gagal === 0 ? 0 : 1);
