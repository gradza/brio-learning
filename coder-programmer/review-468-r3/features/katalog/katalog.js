import { formatHarga, getStatusProduk } from "../../shared/format.js";
export const renderKatalog = (daftar) => daftar.map((p) =>
  `${p.nama} ${formatHarga(p.harga)}${getStatusProduk(p).hampirHabis ? " [Hampir habis]" : ""}`);
