// Public API fitur katalog (maks 3 ekspor). Internal fitur ini tidak
// diimpor fitur lain; kontrak Produk tinggal di entities/product.
import type { Produk } from '../../entities/product/index';
import { formatRupiah } from '../../shared/lib/formatRupiah';

export function labelHargaProduk(produk: Produk): string {
  return `${produk.nama} — ${formatRupiah(produk.harga)}`;
}

export function daftarKatalog(produk: Produk[]): string[] {
  return produk.map(labelHargaProduk);
}
