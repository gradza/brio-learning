// Logika keranjang dipisah dari UI agar bisa dipakai ulang & dites.
export function createCart() {
  let items = [];
  return {
    get items() { return items; },
    add(p) { items = [...items, p]; },
    remove(id) { items = items.filter((i) => i.id !== id); },
    total() { return items.reduce((s, i) => s + i.price, 0); },
  };
}
