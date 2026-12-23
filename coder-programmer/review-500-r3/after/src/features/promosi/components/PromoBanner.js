import { formatRupiah } from "../../../shared/formatRupiah.js";
import { validasiKupon } from "../../../shared/validasiKupon.js";
export function PromoBanner(promosi) {
  const cek = validasiKupon(promosi.kode);
  return cek.valid ? "Hemat " + formatRupiah(promosi.potongan) + " pakai " + cek.kode : "";
}
