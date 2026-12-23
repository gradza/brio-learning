// Composition root: halaman mengintegrasikan fitur; wishlist tak mengimpor shop.
import { createWishlist } from './features/wishlist/hooks/useWishlist.mjs';
import { WishlistPanel } from './features/wishlist/components/WishlistPanel.mjs';
import { EmptyState } from './shared/ui/EmptyState.mjs';
import assert from 'node:assert';

const wishlist = createWishlist();
const kopi = {id: 1, name: 'Kopi'};
console.log(WishlistPanel({items: wishlist.items, onRemove: id => wishlist.remove(id)}));
assert.match(WishlistPanel({items: [], onRemove: () => {}}), /Belum ada item/);
wishlist.add(kopi); wishlist.add(kopi);           // duplikat dicegah
assert.equal(wishlist.items.length, 1);
wishlist.toggle(kopi);                             // toggle menghapus
assert.equal(wishlist.items.length, 0);
wishlist.toggle(kopi);
assert.equal(WishlistPanel({items: wishlist.items, onRemove: () => {}}), 'Kopi [hapus:1]');
// EmptyState generik dipakai ulang untuk keranjang kosong:
assert.match(EmptyState({title: 'Keranjang kosong', description: 'Belanja dulu yuk.'}), /Keranjang kosong/);
console.log('132-r2 OK wishlist mandiri: tambah/duplikat/toggle/kosong, EmptyState generik, integrasi di halaman');
