// Public API fitur checkout (maks 3 ekspor). CheckoutPromoBanner tinggal
// di sini (spesifik checkout), BUKAN di shared/.
import { isiKeranjang } from '../../entities/cart/index';
import { formatRupiah } from '../../shared/lib/formatRupiah';

export function totalCheckout(): number {
  return isiKeranjang().reduce((s, i) => s + i.produk.harga * i.jumlah, 0);
}

export function ringkasanCheckout(): string {
  return `Total: ${formatRupiah(totalCheckout())}`;
}

export function CheckoutPromoBanner(): string {
  return 'Promo checkout: gratis ongkir hari ini';
}
