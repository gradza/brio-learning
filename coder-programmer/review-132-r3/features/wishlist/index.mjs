import { ProductCard } from '../../shared/components/ProductCard.mjs';
export function WishlistPage(products, wishlist) {
  return products.map(p => ProductCard({
    product: p, actionLabel: 'Hapus dari Wishlist',
    onAction: () => wishlist.delete(p.id)})).join('\n');
}
export const hapusDariWishlist = (wishlist, p) => { wishlist.delete(p.id); return wishlist; };
