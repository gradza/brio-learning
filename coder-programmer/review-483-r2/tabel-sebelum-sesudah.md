# 483 r2 tabel model (bukan Lighthouse)

Kondisi model sama: CPU 4x, Slow 4G, median 3x.

| Metrik | Sebelum (median) | Sesudah (median) | Target | Tercapai (model) |
|---|---:|---:|---:|---|
| LCP_s | 4.1 | 2.3 | <=2.5 | ya |
| CLS | 0.28 | 0.04 | <=0.1 | ya |
| INP_ms | 470 | 150 | <=200 | ya |

Hipotesis: preload+fetchpriority hero (LCP) dan reservasi ruang
banner (CLS); pemecahan long task membantu INP.
Trade-off: preload hero bersaing bandwidth dengan CSS/JS awal;
ruang banner kosong sesaat bila promosi gagal dimuat.
Berikutnya: ukur nyata di DevTools/Lighthouse + kompres hero ke AVIF.
