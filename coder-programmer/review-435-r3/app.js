"use strict";
// INP: tampilkan loading SEGERA, lalu sort+render dipecah per chunk dengan
// yield ke main thread agar klik/ketik pengguna tetap direspons.
const produk = Array.from({ length: 600 }, (_, i) => ({
  nama: "Produk " + (i + 1),
  harga: ((i * 7919) % 500 + 10) * 1000,
}));

function yieldKeMainThread() {
  if (window.scheduler && scheduler.yield) return scheduler.yield();
  return new Promise((resolve) => setTimeout(resolve, 0));
}

async function render(mode) {
  const loading = document.getElementById("loading");
  const daftar = document.getElementById("produk");
  loading.hidden = false;               // umpan balik seketika (< 1 frame)
  await yieldKeMainThread();            // beri browser kesempatan melukisnya
  const urut = [...produk].sort((a, b) =>
    mode === "harga-naik" ? a.harga - b.harga
    : mode === "harga-turun" ? b.harga - a.harga
    : a.nama.localeCompare(b.nama));
  daftar.textContent = "";
  const CHUNK = 60;
  for (let i = 0; i < urut.length; i += CHUNK) {
    const frag = document.createDocumentFragment();
    for (const p of urut.slice(i, i + CHUNK)) {
      const li = document.createElement("li");
      li.textContent = p.nama + " - Rp" + p.harga.toLocaleString("id-ID");
      frag.appendChild(li);
    }
    daftar.appendChild(frag);
    await yieldKeMainThread();          // chunk berikutnya setelah yield
  }
  loading.hidden = true;
}

document.getElementById("urut").addEventListener("change", (e) => render(e.target.value));
render("harga-naik");
