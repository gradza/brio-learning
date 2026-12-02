# L79 Ronde 1 — Desain URL Shortener

## Kebutuhan fungsional
- POST /v1/pendek {url} -> kode pendek; GET /{kode} -> redirect 302 ke URL asli.
- Kode unik, pendek (6 karakter), tidak bisa ditebak urutannya dengan mudah.
- Statistik klik per kode (opsional v1).

## Kebutuhan non-fungsional
- 100 juta URL/bulan; baca (redirect) >> tulis; latensi redirect < 50ms (cache).
- Ketersediaan tinggi; kode tidak pernah bentrok.

## Skema tabel urls
```sql
CREATE TABLE urls (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  kode TEXT UNIQUE NOT NULL,
  url_asli TEXT NOT NULL,
  dibuat_pada TEXT NOT NULL,
  klik INTEGER DEFAULT 0
);
CREATE INDEX idx_kode ON urls(kode);
```

## API
- POST /v1/pendek { "url": "https://contoh.com/artikel/panjang" } -> 201 { "kode": "aZ3x9Q", "url_pendek": "https://pn.dk/aZ3x9Q" }
- GET /{kode} -> 302 Location: <url_asli> (404 bila kode tak ada)

## Mengapa kode dari ID lebih aman dari bentrokan
- ID database AUTOINCREMENT dijamin unik oleh DB (tidak ada dua baris ber-id sama).
- Base62(ID) adalah fungsi satu-satu (bijektif): ID berbeda -> kode berbeda, jadi bentrok mustahil
  tanpa perlu cek acak/ulangi. Kode acak justru bisa bentrok dan butuh retry.
