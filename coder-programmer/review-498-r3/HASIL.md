# 498 — Hasil ukur duplikat(emails)

| Pola (n=6000) | lama (ms) | baru (ms) | hasil |
|---|---|---|---|
| unik | 242.7 | 0.98 | [] |
| sama berulang sejak awal | 0.6 | 0.72 | ['[EMAIL-REDACTED]'] |
| duplikat di akhir | 245.7 | 0.98 | ['[EMAIL-REDACTED]'] |

Baru 60.000 unik: 12.2 ms — lebih cepat dari lama 6.000 unik.
Oracle 300 daftar acak (seed 42, panjang 0-30, pool variasi kapital/spasi): persis sama isi + urutan dengan versi lama.

## Penjelasan
Bottleneck: `e in seen` pada list memindai dari awal; pola unik memaksa 0+1+...+5999 ~ 18 juta perbandingan string, dan duplikat-di-akhir sama parahnya karena duplikat baru ketemu setelah seen penuh — sedangkan pola sama-berulang seen-nya cuma 1 elemen sehingga kuadratnya tersembunyi dan uji kecil/seragam tidak akan menangkapnya.
Kompleksitas: lama O(n^2) waktu worst-case, baru O(n) rata-rata (hash set O(1) rata-rata per lookup; worst-case hash collision tetap bisa lebih buruk, tapi bukan pola realistis untuk email).
Memori: lama O(n) untuk list seen + O(d) hasil; baru O(n) set seen + O(d) set sudah + O(d) hasil — konstanta lebih besar (hash table), ditukar dengan waktu linear; urutan hasil dijaga list hasil, bukan set.
