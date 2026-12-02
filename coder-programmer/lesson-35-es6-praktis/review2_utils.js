// L35 Review 2 — "Katalog Produk Diskon": utils (named + default export)
// hitungHargaAkhir memakai parameter default diskon = 0 (produk tanpa diskon
// tetap terhitung normal). buatRingkasan memakai implicit return object literal
// (dibungkus kurung agar tidak dibaca sebagai blok).
export const formatRupiah = (n) => `Rp${n.toLocaleString('id-ID')}`;
export const hitungHargaAkhir = (harga, diskon = 0) => harga * (1 - diskon);
export default (produk) => ({
  nama: produk.nama,
  kategori: produk.detail.kategori,
  kota: produk.detail.gudang.kota,
  hargaAkhir: hitungHargaAkhir(produk.harga, produk.diskon),
});
