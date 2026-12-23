# 500 — Panah impor (A -> B = A mengimpor B)

## Before (pelanggaran)
- app/main -> checkout/components/CheckoutForm (DEEP IMPORT, lewati index)
- app/main -> laporan/LaporanBerat (statis: rute berat masuk bundel awal)
- checkout/components/CheckoutForm -> promosi/utils/validasiKupon (DEEP IMPORT)
- promosi/utils/validasiKupon -> checkout/state/totalBelanja (DEEP IMPORT balik)
- checkout <-> promosi = SIKLUS antar-fitur
- checkout -> shared/storeGlobal (data server promosi di store global, pemilik kabur)

## After (refactor)
- app/main -> checkout/index (public API) ; app/main -dynamic-> laporan/index (lazy)
- checkout/components/CheckoutForm -> promosi/index (public API, satu arah)
- checkout + promosi -> shared/validasiKupon, shared/formatRupiah (util bersama murni)
- promosi/hooks/usePromosi -> promosi/api/promosiApi (hook/query pemilik data server)
- Tidak ada panah balik promosi -> checkout: siklus putus.
