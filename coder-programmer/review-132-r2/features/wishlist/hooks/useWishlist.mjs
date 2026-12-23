export function createWishlist() {
  let items = [];
  return {
    get items() { return [...items]; },
    add(p) { if (!items.some(x => x.id === p.id)) items.push({id: p.id, name: p.name}); },
    remove(id) { items = items.filter(x => x.id !== id); },
    toggle(p) { items.some(x => x.id === p.id) ? this.remove(p.id) : this.add(p); },
  };
}
