// Logika bisnis; menerima storage sebagai parameter; tidak membuat DOM.
export function createFavoritService(storage) {
  return {
    isFavorit: (id) => storage.baca().includes(id),
    toggleFavorit(id) {
      const ids = storage.baca();
      const baru = ids.includes(id) ? ids.filter((x) => x !== id) : [...ids, id];
      storage.simpan(baru);
      return baru;
    },
  };
}
