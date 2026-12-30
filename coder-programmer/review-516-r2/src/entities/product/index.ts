// Kontrak domain bersama: tipe Produk dipakai katalog, checkout, dan profil
// lewat public API ini — bukan dari internal fitur katalog.
export interface Produk {
  id: string;
  nama: string;
  harga: number;
}
