// review2_script.js — Logika Daftar Tugas Interaktif (L20 Putaran 2).
// Dipakai oleh review2_tugas.html lewat <script src="review2_script.js">.
// Event delegation: SATU listener pada #daftar-tugas melayani tombol
// Selesai/Hapus dan teks tugas — termasuk tugas yang baru dibuat
// setelah halaman dimuat, karena listener-nya ada di elemen induk.
const inputTugas = document.querySelector("#input-tugas");
const tombolTambah = document.querySelector("#tombol-tambah");
const daftar = document.querySelector("#daftar-tugas");
const penghitung = document.querySelector("#penghitung");
const peringatan = document.querySelector("#peringatan");
const tombolFilter = document.querySelectorAll(".filter");

let filterAktif = "semua";

function perbaruiPenghitung() {
  let belum = 0;
  daftar.querySelectorAll("li").forEach((item) => {
    if (!item.classList.contains("selesai")) belum++;
  });
  penghitung.textContent = belum + " tugas belum selesai";
}

function terapkanFilter() {
  daftar.querySelectorAll("li").forEach((item) => {
    const selesai = item.classList.contains("selesai");
    const sembunyi =
      (filterAktif === "aktif" && selesai) ||
      (filterAktif === "selesai" && !selesai);
    item.classList.toggle("tersembunyi", sembunyi);
  });
}

function tambahTugas() {
  const nama = inputTugas.value.trim();
  if (nama === "") {
    peringatan.textContent = "Tulis dulu tugasnya sebelum menambahkan.";
    return;
  }
  peringatan.textContent = "";

  const item = document.createElement("li");
  item.className = "tugas";
  const teks = document.createElement("span");
  teks.className = "teks";
  teks.textContent = nama;
  const tombolSelesai = document.createElement("button");
  tombolSelesai.className = "tombol-selesai";
  tombolSelesai.textContent = "Selesai";
  const tombolHapus = document.createElement("button");
  tombolHapus.className = "tombol-hapus";
  tombolHapus.textContent = "Hapus";
  item.appendChild(teks);
  item.appendChild(tombolSelesai);
  item.appendChild(tombolHapus);
  daftar.appendChild(item);

  inputTugas.value = "";
  perbaruiPenghitung();
  terapkanFilter();
}

tombolTambah.addEventListener("click", tambahTugas);
inputTugas.addEventListener("keydown", (event) => {
  if (event.key === "Enter") tambahTugas();
});

// Event delegation: satu listener di daftar induk.
daftar.addEventListener("click", (event) => {
  const target = event.target;
  const item = target.closest("li");
  if (!item) return;
  if (target.classList.contains("tombol-hapus")) {
    item.remove();
  } else if (
    target.classList.contains("tombol-selesai") ||
    target.classList.contains("teks")
  ) {
    item.classList.toggle("selesai");
  }
  perbaruiPenghitung();
  terapkanFilter();
});

tombolFilter.forEach((tombol) => {
  tombol.addEventListener("click", () => {
    filterAktif = tombol.dataset.filter;
    tombolFilter.forEach((t) => t.classList.toggle("aktif", t === tombol));
    terapkanFilter();
  });
});

perbaruiPenghitung();
