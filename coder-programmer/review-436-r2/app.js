// 436 - Pertahanan XSS: textContent + createElement + validasi URL hanya https:.
"use strict";

// Hanya terima URL https: yang valid; skema lain (javascript:, data:, http:) ditolak.
function validateHttpsUrl(input) {
  try {
    const url = new URL(String(input).trim());
    return url.protocol === "https:" ? url : null;
  } catch {
    return null;
  }
}

// Nama pengguna selalu ditulis sebagai TEKS, tidak pernah sebagai HTML.
function setText(el, text) {
  el.textContent = String(text);
  return el;
}

function renderProfile(nama, urlInput, container) {
  container.replaceChildren();
  const namaEl = document.createElement("p");
  setText(namaEl, nama); // payload seperti <img onerror=...> tampil sebagai teks biasa
  container.appendChild(namaEl);
  const url = validateHttpsUrl(urlInput);
  if (url) {
    const tautan = document.createElement("a");
    tautan.href = url.href; // sudah tervalidasi https:
    setText(tautan, url.href);
    container.appendChild(tautan);
  } else {
    const peringatan = document.createElement("p");
    setText(peringatan, "URL ditolak: hanya https: yang diterima.");
    container.appendChild(peringatan);
  }
}

if (typeof document !== "undefined") {
  document.getElementById("tampil").addEventListener("click", () => {
    renderProfile(
      document.getElementById("nama").value,
      document.getElementById("url").value,
      document.getElementById("hasil")
    );
  });
}

// Agar logika yang sama bisa diuji di Node tanpa browser.
if (typeof module !== "undefined" && module.exports) {
  module.exports = { validateHttpsUrl, setText };
}
