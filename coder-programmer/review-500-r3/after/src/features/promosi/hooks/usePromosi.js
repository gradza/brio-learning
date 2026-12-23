import { ambilPromosiAktif } from "../api/promosiApi.js";
// Hook/query pemilik data server: cache per queryKey di lapisan query,
// bukan store global; komponen cukup membaca hasil hook ini.
export function usePromosi(queryClient) {
  return queryClient.useQuery({ queryKey: ["promosi", "aktif"], queryFn: ambilPromosiAktif });
}
