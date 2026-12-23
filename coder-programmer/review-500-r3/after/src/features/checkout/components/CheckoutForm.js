import { PromoBanner, usePromosi } from "../../promosi/index.js";
import { formatRupiah } from "../../../shared/formatRupiah.js";
import { validasiKupon } from "../../../shared/validasiKupon.js";
export function CheckoutForm(kode, total, queryClient) {
  const cek = validasiKupon(kode);
  const promosi = usePromosi(queryClient);
  return { kupon: cek, total: formatRupiah(total), banner: PromoBanner(promosi.data ?? { kode: "", potongan: 0 }) };
}
