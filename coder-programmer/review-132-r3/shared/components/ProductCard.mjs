import { formatCurrency } from '../lib/formatCurrency.mjs';
// Presentasional murni: hanya props, tak mengimpor hook/state fitur apa pun.
export function ProductCard({ product, actionLabel, onAction }) {
  return `${product.name} — ${formatCurrency(product.price)} [${actionLabel}]`;
}
