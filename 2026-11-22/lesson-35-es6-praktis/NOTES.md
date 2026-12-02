# L35 Review 2 — "Katalog Produk Diskon" (3 file module).
# data.js: default export 5 produk bersarang (1 tanpa diskon, 1 stok 0).
# utils.js: named export formatRupiah + hitungHargaAkhir (default diskon = 0);
# default export buatRingkasan (implicit return object literal, dibungkus kurung).
# main.js: filter stok > 0, map ringkasan (nested destructuring + rename + default),
# sort harga akhir termurah -> Susu UHT Rp14.400, Roti Gandum Rp22.000,
# Gula Aren Rp30.000, Kopi Arabika Rp67.500. Teh Melati (stok 0) tidak tampil.
# Kuis Review 2: impor named + default = import hitungTotal, { formatHarga }
# from './utils.js'; (jawaban benar).

# L35 Review 3 — "Keranjang Belanja" (3 file module, semua arrow function).
# data.js: 4 produk bersarang (1 tanpa diskon, 1 stok 0). utils.js: named arrow
# hitungHargaAkhir (implicit return) + formatRupiah. main.js: import dengan alias
# (formatRupiah as rupiah), nested destructuring + default diskon 0, filter stok
# > 0, map ringkas, reduce total -> Rp8.935.000. Monitor (stok 0) tidak terhitung.
# Kuis Review 3: diskon = 10 karena properti tidak ada -> nilai default dipakai
# (jawaban benar).
