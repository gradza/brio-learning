"use strict";
// 484 r2: pertahanan berlapis XSS, teks aman, tanpa inline handler.
function urlProfilAman(masukan) {
  let u;
  try { u = new URL(masukan); } catch { return null; }
  return (u.protocol === "http:" || u.protocol === "https:") ? u.href : null;
}
if (typeof document !== "undefined") {
  const q = new URLSearchParams(location.search).get("q") ?? "";
  const judul = document.createElement("h1");
  judul.textContent = "Hasil untuk: " + q;               // payload jadi teks
  const jumlah = document.createElement("p");
  jumlah.textContent = "0 hasil untuk kata kunci tersebut.";
  document.body.append(judul, jumlah);
  document.querySelector("#form-url").addEventListener("submit", (e) => {
    e.preventDefault();
    const aman = urlProfilAman(document.querySelector("#url").value);
    const pesan = document.querySelector("#pesan");
    if (!aman) { pesan.textContent = "URL ditolak: hanya http/https yang diizinkan."; return; }
    const a = document.createElement("a");
    a.href = aman; a.textContent = aman; pesan.replaceChildren(a);
  });
}
if (typeof module !== "undefined") module.exports = { urlProfilAman };
