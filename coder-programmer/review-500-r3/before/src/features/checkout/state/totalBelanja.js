import { validasiKupon } from "../../promosi/utils/validasiKupon.js";
// Siklus nyata: totalBelanja -> validasiKupon -> totalBelanja.
export function totalBelanja(kode = "") {
  return validasiKupon(kode) ? 135000 : 150000;
}
