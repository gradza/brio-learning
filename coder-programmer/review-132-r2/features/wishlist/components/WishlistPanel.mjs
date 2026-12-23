import { EmptyState } from '../../../shared/ui/EmptyState.mjs';
export function WishlistPanel({ items, onRemove }) {
  if (!items.length) return EmptyState({title: 'Belum ada item', description: 'Tambahkan produk favoritmu.'});
  return items.map(p => `${p.name} [hapus:${p.id}]`).join('\n');
}
