# 483 r3 tabel model (bukan DevTools)

Kondisi model: Slow 4G + CPU 4x.

| Metrik | Sebelum | Sesudah | Target |
|---|---:|---:|---:|
| LCP_s | 3.8 | 2.1 | <2.5 |
| INP_ms | 420 | 160 | <200 |
| CLS | 0.24 | 0.05 | <0.1 |

Perbaikan: preload+fetchpriority hero (LCP), ruang banner+dimensi gambar
(CLS), render filter bertahap dengan yield (INP), font swap.
Trade-off terbesar: preload hero+font berebut bandwidth Slow 4G dengan JS;
karena itu hanya hero (elemen LCP) yang di-preload, gambar produk lazy.
