// L35 Review 3 — "Keranjang Belanja": utils (named arrow exports, implicit return)
export const hitungHargaAkhir = (harga, diskon = 0) => harga * (1 - diskon);
export const formatRupiah = (n) => `Rp${n.toLocaleString('id-ID')}`;
