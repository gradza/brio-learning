// L35 Review 2 — "Katalog Produk Diskon": main
// filter stok habis -> map ringkasan (nested destructuring + rename + default)
// -> sort harga akhir termurah. Produk tanpa diskon tetap normal, stok 0 tidak tampil.
import produk from './review2_data.js';
import buatRingkasan, { formatRupiah, hitungHargaAkhir } from './review2_utils.js';

const tersedia = produk.filter((p) => p.stok > 0);
const ringkasan = tersedia
  .map((p) => {
    const { nama: namaProduk, harga, diskon = 0,
      detail: { kategori, gudang: { kota } } } = p;
    return { ...buatRingkasan(p), namaProduk, harga, diskon, kategori, kota };
  })
  .sort((a, b) => a.hargaAkhir - b.hargaAkhir);

for (const r of ringkasan) {
  console.log(`${r.namaProduk} | ${r.kategori} | ${r.kota} | ${formatRupiah(r.hargaAkhir)}`);
}

import assert from 'node:assert';
assert.strictEqual(tersedia.length, 4, 'Teh Melati (stok 0) harus terbuang');
assert.strictEqual(hitungHargaAkhir(30000), 30000, 'tanpa diskon = harga normal');
assert.deepStrictEqual(
  ringkasan.map((r) => r.namaProduk),
  ['Susu UHT', 'Roti Gandum', 'Gula Aren', 'Kopi Arabika']
);
assert.deepStrictEqual(
  ringkasan.map((r) => r.hargaAkhir),
  [14400, 22000, 30000, 67500]
);
console.log('L35 Review 2 OK');
