import { validasiKupon } from "../../promosi/utils/validasiKupon.js";
import { storeGlobal } from "../../../shared/storeGlobal.js";
export function CheckoutForm(kode) {
  return validasiKupon(kode) && storeGlobal.promosiAktif;
}
