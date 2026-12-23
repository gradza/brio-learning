import { formatHarga } from "../../shared/format.js";
export const MAKS_FAVORIT = 5;  // diubah 3 -> 5 tanpa menyentuh Katalog
export function tambahFavorit(ids, id) {
  if (ids.includes(id)) return ids;
  if (ids.length >= MAKS_FAVORIT) throw new Error("favorit penuh");
  return [...ids, id];
}
export const renderFavorit = (daftar) => daftar.map((p) => `${p.nama} ${formatHarga(p.harga)}`);
