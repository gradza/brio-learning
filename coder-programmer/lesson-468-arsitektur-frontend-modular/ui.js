// Lapisan UI: render string dari data terformat; tidak fetch sendiri.
import { rupiah } from "./format.js";
export function renderProduk(p) {
  return `<li>${p.nama} — ${rupiah(p.harga)}</li>`;
}
