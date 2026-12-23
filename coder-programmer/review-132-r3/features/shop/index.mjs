import { ProductCard } from '../../shared/components/ProductCard.mjs';
export function ShopPage(products, cart) {
  return products.map(p => ProductCard({
    product: p, actionLabel: 'Tambah ke Keranjang',
    onAction: () => cart.push(p.id)})).join('\n');
}
export const tambahKeKeranjang = (cart, p) => { cart.push(p.id); return cart; };
