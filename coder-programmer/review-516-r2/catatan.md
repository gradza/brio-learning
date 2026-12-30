# Review 516 r2 — Arsitektur Frontend (reviewId 390)

## Pelanggaran yang dibedah & perbaikannya

| # | Pelanggaran awal | Perbaikan |
|---|---|---|
| 1 | Checkout mengimpor internal katalog | Kontrak `Produk` pindah ke domain bersama `entities/product` public API; checkout/katalog mengimpor dari sana |
| 2 | Profil mengubah store internal checkout | State keranjang milik `entities/cart`; fitur lain hanya lewat public API-nya (`tambahKeKeranjang`/`isiKeranjang`), profil hanya membaca |
| 3 | `shared/` berisi `CheckoutPromoBanner` | Banner spesifik checkout pindah ke `features/checkout`; `shared/` hanya util generik |
| 4 | `formatRupiah` duplikat di beberapa fitur | Satu definisi di `shared/lib/formatRupiah.ts`, semua fitur mengimpor dari sana |

## Impor sebelum → sesudah

```ts
// SEBELUM (checkout menembus internal katalog + duplikat formatRupiah)
import { Produk } from '../katalog/internal/tipe';
import { formatRupiah } from '../katalog/internal/format'; // salinan lain ada di profil

// SESUDAH (kontrak domain bersama + util generik shared)
import type { Produk } from '../../entities/product/index';
import { formatRupiah } from '../../shared/lib/formatRupiah';
import { isiKeranjang } from '../../entities/cart/index';
```

## Struktur & diagram dependensi

```
src/
  shared/lib/formatRupiah.ts      <- generik, tidak bergantung apa pun
  entities/product/index.ts       <- kontrak Produk
  entities/cart/index.ts          -> entities/product
  features/katalog/index.ts       -> entities/product, shared/lib   (2 ekspor)
  features/checkout/index.ts      -> entities/cart, shared/lib      (3 ekspor, termasuk CheckoutPromoBanner)
  features/profil/index.ts        -> entities/cart                  (1 ekspor)

features ──> entities ──> (domain)
   │            ▲
   └──> shared/lib        (tidak ada panah antar-fitur, tidak ada impor internal)
```

Aturan yang dijaga: dependensi hanya mengalir fitur → entitas/shared; antar-fitur tidak saling mengimpor; tiap fitur mengekspos public API `index.ts` maksimal 3 ekspor; `shared/` hanya berisi yang benar-benar generik.

## Verifikasi main.py

Memeriksa seluruh `src/**/*.ts`: (1) tidak ada impor mengandung `internal`, (2) `formatRupiah` tepat satu definisi dan berada di `src/shared/lib/formatRupiah.ts`, (3) public API tiap fitur ≤3 ekspor (checkout 3, katalog 2, profil 1), bonus `shared/` tanpa komponen Checkout/Promo. Hasil: PASS.

## Kuis

Soal: checkout mengimpor `Produk` dan `formatRupiah` dari internal katalog — perbaikan yang benar?

**Jawaban benar: opsi indeks 2** — pisahkan menurut sifatnya: `formatRupiah` yang generik lintas fitur pindah ke `shared/lib`, sedangkan kontrak `Produk` adalah konsep domain bersama sehingga tinggal di lapisan domain/entitas bersama dan diakses lewat public API-nya; checkout tidak lagi menembus internal katalog untuk keduanya.
