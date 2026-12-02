// L35 Review 3 — "Keranjang Belanja": main
// Semua logika arrow function (tanpa `function`). Import dengan alias:
// formatRupiah diimpor sebagai `rupiah`. Destructuring bersarang + default
// diskon = 0; filter stok > 0; map ringkas; reduce total belanja.
import produk from './review3_data.js';
import { hitungHargaAkhir, formatRupiah as rupiah } from './review3_utils.js';

const ringkas = produk
  .filter((p) => p.stok > 0)
  .map((p) => {
    const { nama, harga, diskon = 0, kategori: { nama: namaKategori } } = p;
    return { nama, kategori: namaKategori, hargaAkhir: hitungHargaAkhir(harga, diskon) };
  });
const total = ringkas.reduce((acc, r) => acc + r.hargaAkhir, 0);

for (const r of ringkas) {
  console.log(`${r.nama} | ${r.kategori} | ${rupiah(r.hargaAkhir)}`);
}
console.log('Total belanja:', rupiah(total));

import assert from 'node:assert';
assert.strictEqual(ringkas.length, 3, 'Monitor (stok 0) harus terbuang');
assert.strictEqual(hitungHargaAkhir(8500000), 8500000, 'produk tanpa diskon = harga penuh');
assert.deepStrictEqual(
  ringkas.map((r) => r.nama),
  ['Keyboard', 'Mouse', 'Laptop']
);
assert.strictEqual(total, 350000 * 0.9 + 150000 * 0.8 + 8500000);
assert.ok(Math.abs(total - 8935000) < 0.01, 'total harus Rp8.935.000 (toleransi float)');
console.log('L35 Review 3 OK');
