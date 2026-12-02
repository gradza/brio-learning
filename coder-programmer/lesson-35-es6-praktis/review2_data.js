// L35 Review 2 — "Katalog Produk Diskon": data (default export)
// 5 produk bersarang; satu tanpa diskon (Gula Aren), satu stok 0 (Teh Melati).
const produk = [
  { id: 1, nama: 'Kopi Arabika', harga: 75000, stok: 12, diskon: 0.1,
    detail: { kategori: 'Minuman', gudang: { kota: 'Bandung', kode: 'BDG-01' } } },
  { id: 2, nama: 'Teh Melati', harga: 25000, stok: 0, diskon: 0.05,
    detail: { kategori: 'Minuman', gudang: { kota: 'Jakarta', kode: 'JKT-02' } } },
  { id: 3, nama: 'Gula Aren', harga: 30000, stok: 20,
    detail: { kategori: 'Bahan', gudang: { kota: 'Yogyakarta', kode: 'YOG-03' } } },
  { id: 4, nama: 'Susu UHT', harga: 18000, stok: 5, diskon: 0.2,
    detail: { kategori: 'Minuman', gudang: { kota: 'Surabaya', kode: 'SBY-04' } } },
  { id: 5, nama: 'Roti Gandum', harga: 22000, stok: 8, diskon: 0,
    detail: { kategori: 'Makanan', gudang: { kota: 'Bandung', kode: 'BDG-05' } } },
];
export default produk;
