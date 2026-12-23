
"use strict";
// 484 r3: Kartu Profil aman. Teks via textContent, URL hanya https.
function urlHttpsAman(masukan) {
  let u;
  try { u = new URL(masukan); } catch { return null; }
  return u.protocol === "https:" ? u.href : null;
}
if (typeof document !== "undefined") {
  document.querySelector("#form").addEventListener("submit", (e) => {
    e.preventDefault();
    const kartu = document.createElement("section");
    const nama = document.createElement("h2");
    nama.textContent = document.querySelector("#nama").value;
    const bio = document.createElement("p");
    bio.textContent = document.querySelector("#bio").value;
    kartu.append(nama, bio);
    const aman = urlHttpsAman(document.querySelector("#url").value);
    if (aman) {
      const a = document.createElement("a");
      a.href = aman; a.textContent = aman; a.rel = "noopener noreferrer";
      kartu.append(a);
    } else {
      const peringatan = document.createElement("p");
      peringatan.textContent = "URL ditolak: hanya https yang diizinkan.";
      kartu.append(peringatan);              // bukan tautan, tidak bisa diklik
    }
    document.querySelector("#hasil").replaceChildren(kartu);
  });
}
if (typeof module !== "undefined") module.exports = { urlHttpsAman };
