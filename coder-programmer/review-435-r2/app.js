// 435 - Handler filter 2000 item: versi buruk sinkron vs versi baik chunking.
"use strict";
const CHUNK = 50; // maksimum item per tugas agar tidak ada long task besar
const ITEMS = Array.from({ length: 2000 }, (_, i) => ({ id: i, nama: "item-" + i }));

const daftar = document.getElementById("daftar");
const skeleton = document.getElementById("skeleton");
const statusEl = document.getElementById("status");

function cocok(item, kataKunci) {
  return item.nama.includes(kataKunci);
}
function buatBaris(item) {
  const li = document.createElement("li");
  li.textContent = item.nama;
  return li;
}
function yieldKeBrowser() {
  // Beri browser kesempatan menggambar & menanggapi input di antara chunk.
  if (window.scheduler && typeof window.scheduler.yield === "function") {
    return window.scheduler.yield();
  }
  return new Promise((resolve) => requestAnimationFrame(() => setTimeout(resolve, 0)));
}

// BURUK: semua item dirender dalam satu tugas sinkron -> long task, INP memburuk,
// browser tidak sempat menggambar sampai selesai.
function renderBuruk(kataKunci) {
  daftar.replaceChildren();
  for (const item of ITEMS) {
    if (cocok(item, kataKunci)) daftar.appendChild(buatBaris(item));
  }
  statusEl.textContent = "Buruk: selesai sinkron, " + daftar.childElementCount + " item.";
}

// BAIK: skeleton tinggi tetap tampil seketika, lalu render per chunk 50 item
// memakai DocumentFragment dan yield di antara chunk.
async function renderBaik(kataKunci) {
  skeleton.style.display = "block"; // seketika, tinggi tetap 480px (lihat CSS)
  daftar.replaceChildren();
  await yieldKeBrowser();
  const hasil = ITEMS.filter((item) => cocok(item, kataKunci));
  for (let i = 0; i < hasil.length; i += CHUNK) {
    const frag = document.createDocumentFragment();
    for (const item of hasil.slice(i, i + CHUNK)) frag.appendChild(buatBaris(item));
    daftar.appendChild(frag);
    await yieldKeBrowser();
  }
  skeleton.style.display = "none";
  statusEl.textContent = "Baik: selesai chunking, " + hasil.length + " item.";
}

document.getElementById("btn-buruk").addEventListener("click", () =>
  renderBuruk(document.getElementById("filter").value));
document.getElementById("btn-baik").addEventListener("click", () =>
  renderBaik(document.getElementById("filter").value));
document.getElementById("filter").addEventListener("input", (e) => renderBaik(e.target.value));
