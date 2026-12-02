const angkaEl = document.querySelector("#angka");
    const pesanEl = document.querySelector("#pesan");
    const tombolTambah = document.querySelector("#tombol-tambah");
    const tombolKurang = document.querySelector("#tombol-kurang");
    const tombolReset = document.querySelector("#tombol-reset");
    const inputNama = document.querySelector("#input-nama");
    const tombolSapa = document.querySelector("#tombol-sapa");
    const sapaanEl = document.querySelector("#sapaan");

    let hitung = 0;

    function perbaruiTampilan() {
      angkaEl.textContent = hitung;
      // Pesan berubah saat angka mencapai 10 (dan tetap tampil di atas 10)
      pesanEl.textContent = hitung >= 10 ? "Hebat! Kamu sudah mencapai 10 🎉" : "";
    }

    tombolTambah.addEventListener("click", () => {
      hitung++;
      perbaruiTampilan();
    });

    tombolKurang.addEventListener("click", () => {
      hitung--;
      perbaruiTampilan();
    });

    tombolReset.addEventListener("click", () => {
      hitung = 0;
      perbaruiTampilan();
    });

    tombolSapa.addEventListener("click", () => {
      const nama = inputNama.value.trim();
      sapaanEl.textContent = nama === "" ? "Halo! Tulis namamu dulu ya." : "Halo, " + nama + "!";
    });
