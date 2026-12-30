import type { Produk } from '../product/index';

export interface ItemKeranjang {
  produk: Produk;
  jumlah: number;
}

// Store keranjang milik entitas cart; fitur lain mengubahnya hanya lewat
// fungsi public API ini, bukan menyentuh state internal checkout/profil.
const items: ItemKeranjang[] = [];

export function tambahKeKeranjang(produk: Produk, jumlah = 1): void {
  items.push({ produk, jumlah });
}

export function isiKeranjang(): readonly ItemKeranjang[] {
  return items;
}
