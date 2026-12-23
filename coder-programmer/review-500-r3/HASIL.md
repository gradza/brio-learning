# 500 — Bukti validator + model bundel

Before: deep import 5x ['main.js -> ../features/checkout/components/CheckoutForm.js', 'main.js -> ../features/laporan/LaporanBerat.js', 'CheckoutForm.js -> ../../promosi/utils/validasiKupon.js', 'totalBelanja.js -> ../../promosi/utils/validasiKupon.js', 'validasiKupon.js -> ../../checkout/state/totalBelanja.js']
Before: siklus validasiKupon.js -> totalBelanja.js -> validasiKupon.js
After: deep import 0x, siklus: tidak ada
Bundel awal (model byte statis dari app/main.js): 2248 byte, 9 berkas
Chunk lazy laporan (dynamic import): 5362 byte, 2 berkas ['LaporanBerat.js', 'index.js']

Jujur: model byte eksplisit tanpa bundler — jumlah byte berkas terjangkau impor statis vs dinamis; bukan output bundler asli, tree-shaking/minify tidak dimodelkan.
