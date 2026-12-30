// Public API fitur profil (maks 3 ekspor). Profil TIDAK mengubah store
// internal checkout; ia hanya membaca lewat public API entitas cart.
import { isiKeranjang } from '../../entities/cart/index';

export function jumlahItemDiProfil(): number {
  return isiKeranjang().reduce((s, i) => s + i.jumlah, 0);
}
