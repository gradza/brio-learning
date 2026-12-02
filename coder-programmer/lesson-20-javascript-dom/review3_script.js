// review3_script.js — Logika Daftar Tugas Interaktif (L20 Putaran 3).
// Dipakai oleh review3_tugas.html lewat <script src="review3_script.js">.
// Baru dibanding Putaran 2: penanda selesai berupa checkbox, plus tombol
// "Hapus yang Selesai". Event delegation: SATU listener pada #daftar-tugas
// melayani checkbox, teks tugas, dan tombol Hapus — termasuk tugas yang
// baru dibuat setelah halaman dimuat, karena listener-nya ada di elemen
// induk dan klik dari anak "menggelembung" (bubble) ke induk.
const inputTugas = document.querySelector("#input-tugas");
const tombolTambah = document.querySelector("#tombol-tambah");
const daftar = document.querySelector("#daftar-tugas");
const penghitung = document.querySelector("#penghitung");
const peringatan = document.querySelector("#peringatan");
const tombolFilter = document.querySelectorAll(".tombol-filter");
const tombolHapusSelesai = document.querySelector("#tombol-hapus-selesai");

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

  // Checkbox penanda selesai (bukan tombol): dicentang = tugas selesai.
  const checkbox = document.createElement("input");
  checkbox.type = "checkbox";
  checkbox.className = "checkbox-selesai";
  checkbox.setAttribute("aria-label", "Tandai selesai: " + nama);

  const teks = document.createElement("span");
  teks.className = "teks";
  teks.textContent = nama;

  const tombolHapus = document.createElement("button");
  tombolHapus.className = "tombol-hapus";
  tombolHapus.textContent = "Hapus";

  item.appendChild(checkbox);
  item.appendChild(teks);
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
    target.classList.contains("checkbox-selesai") ||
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

// Hapus semua tugas yang sudah selesai, tanpa menyentuh yang aktif.
tombolHapusSelesai.addEventListener("click", () => {
  daftar.querySelectorAll("li").forEach((item) => {
    if (item.classList.contains("selesai")) item.remove();
  });
  perbaruiPenghitung();
  terapkanFilter();
});

perbaruiPenghitung();
