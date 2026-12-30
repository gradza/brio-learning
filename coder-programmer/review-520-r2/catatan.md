# Review 520 ronde 2 — Pipeline ETL idempotent

ReviewId 391. Latihan: `main.py` (stdlib + SQLite). `order_id` adalah
PRIMARY KEY tabel `orders`; upsert hanya menimpa baris lama bila
`updated_at` yang masuk lebih baru; baris invalid masuk tabel `karantina`
dengan hash SHA-256 payload sebagai PRIMARY KEY.

## Data dan urutan jalan

- **Batch1**: 8 pesanan valid (ORD-001 s.d. ORD-008).
- **Batch2**: 3 sama persis (ORD-001–003), 2 lama berubah status dengan
  `updated_at` lebih baru (ORD-004 `menunggu`→`dibayar`,
  ORD-005 `menunggu`→`dibatalkan`), 2 baru (ORD-009, ORD-010), 3 invalid
  (ORD-011 total negatif, `order_id` kosong, ORD-012 `updated_at`
  "kemarin sore").
- Urutan eksekusi: **batch1 → batch2 → batch2 (ulang) → batch1 (ulang)**.

| Run | Insert | Update | Diabaikan | Karantina baru | Karantina duplikat | Orders | Karantina |
|---|---|---|---|---|---|---|---|
| batch1 | 8 | 0 | 0 | 0 | 0 | 8 | 0 |
| batch2 | 2 | 2 | 3 | 3 | 0 | 10 | 3 |
| batch2 (ulang) | 0 | 0 | 7 | 0 | 3 | 10 | 3 |
| batch1 (ulang) | 0 | 0 | 8 | 0 | 0 | 10 | 3 |

Hasil akhir terverifikasi assert: **10 order unik**, ORD-004 tetap `dibayar`
dan ORD-005 tetap `dibatalkan` (tidak kembali ke `menunggu` walau batch1
lama dijalankan lagi sesudahnya), **karantina tetap 3**.

## Penjelasan

- **Idempotent** berarti menjalankan pipeline berapa kali pun dengan input
  yang sama menghasilkan keadaan akhir yang sama. Tiga mekanisme di latihan
  ini yang menjaminnya:
  1. `order_id` PRIMARY KEY — identitas alami pesanan; baris yang sama tidak
     bisa masuk dua kali sebagai baris terpisah.
  2. Upsert berpenjaga waktu:
     `ON CONFLICT(order_id) DO UPDATE ... WHERE excluded.updated_at > orders.updated_at`
     — data lama yang diputar ulang tidak menimpa data yang lebih baru,
     jadi urutan kedatangan batch yang kacau tidak merusak keadaan.
  3. Karantina ber-hash — baris invalid yang sama dikenali lewat hash
     payload-nya (`INSERT OR IGNORE`), jadi run ulang tidak menggandakan
     karantina, dan baris invalid tidak menghentikan batch (baris valid
     lain tetap masuk) serta bisa diaudit alasannya
     (`total negatif`, `order_id kosong`, `updated_at tidak valid`).
- Tanpa penjaga `updated_at`, upsert biasa ("yang terakhir datang menang")
  akan mengembalikan ORD-004/005 ke status lama saat batch1 diulang —
  persis kegagalan yang dicegah di sini.

## Kuis

Soal: pipeline memproses 1000 transaksi, berhenti di transaksi ke-600, lalu
dijalankan ulang — bagaimana agar tidak ada duplikat?
**Jawaban: indeks 2 — jadikan ID transaksi PRIMARY KEY dan upsert/abaikan
konflik.**
Alasan: run ulang akan memproses lagi 600 transaksi pertama; dengan ID
sebagai primary key, transaksi yang sudah masuk dikenali sebagai konflik
dan diabaikan/diperbarui secara aman, sedangkan 400 sisanya masuk sebagai
baru. Tanpa kunci identitas itu, run ulang menggandakan 600 baris pertama,
dan mengandalkan "ingat posisi terakhir" saja rapuh karena crash bisa
terjadi di tengah penulisan.
