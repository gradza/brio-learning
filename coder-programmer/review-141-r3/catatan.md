# 141 R3 — Drift & rollback
Laporan batch terburuk: PSI jauh >0,2, data hilang ~15%, pendapatan+skor bergeser >0,5 SD
(angka persis di output main.py) -> MERAH. Dugaan: bug pipeline (nilai hilang) dan/atau
perubahan populasi. Keputusan: hentikan kepercayaan otomatis, investigasi pipeline,
kumpulkan label baru; rollback aturan/model sebelumnya bila dampak bisnis nyata. Tidak
langsung latih ulang: drift bisa berasal dari data rusak — melatih ulang pada data rusak
mengabadikan kerusakan; perlu label ground truth untuk membuktikan akurasi turun.
Kuis: uji v2 trafik nyata tanpa mengubah hasil pengguna = shadow deployment.
