import { totalBelanja } from "../../checkout/state/totalBelanja.js";
export function validasiKupon(kode) {
  return kode.length >= 4 && totalBelanja() > 0;
}
