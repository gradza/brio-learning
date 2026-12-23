# 498 benchmark duplikat (data unik, kasus terburuk)

| n | lambat (ms) | cepat (ms) | rasio |
|---:|---:|---:|---:|
| 500 | 7.38 | 0.024 | 308x |
| 1000 | 22.37 | 0.045 | 492x |
| 2000 | 110.46 | 0.134 | 824x |

Selisih membesar karena lambat O(n^2): n naik 4x -> kerja ~16x;
cepat O(n): n naik 4x -> kerja ~4x. Profiling dulu, baru optimasi.
