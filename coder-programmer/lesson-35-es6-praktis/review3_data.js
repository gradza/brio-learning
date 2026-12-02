// L35 Review 3 — "Keranjang Belanja": data (default export)
// 4 produk bersarang; satu tanpa diskon (Laptop), satu stok 0 (Monitor).
const produk = [
  { id: 1, nama: 'Keyboard', harga: 350000, stok: 3, diskon: 0.1,
    kategori: { nama: 'Aksesoris', kode: 'AKS' } },
  { id: 2, nama: 'Mouse', harga: 150000, stok: 10, diskon: 0.2,
    kategori: { nama: 'Aksesoris', kode: 'AKS' } },
  { id: 3, nama: 'Monitor', harga: 1200000, stok: 0, diskon: 0.15,
    kategori: { nama: 'Elektronik', kode: 'ELK' } },
  { id: 4, nama: 'Laptop', harga: 8500000, stok: 2,
    kategori: { nama: 'Elektronik', kode: 'ELK' } },
];
export default produk;
