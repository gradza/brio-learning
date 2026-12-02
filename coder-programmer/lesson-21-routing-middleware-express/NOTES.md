# NOTES.md — L21 "Routing dan Middleware di Express" (Putaran 1)

- Track: Backend & API · Level: Pemula · XP: 50
- Sumber: "10 best practices every Node.js developer must follow" — https://dhiwise.hashnode.dev/10-best-practices-every-nodejs-developer-must-follow

## Ringkasan materi
1. **Routing** = aturan method + URL: `GET /produk/:id` mengambil satu produk (parameter dinamis `:id`), `POST /produk` membuat produk baru; query seperti `?cari=buku` memfilter lewat `req.query`.
2. **Middleware** = fungsi di tengah jalan antara request masuk dan handler akhir; bisa logging, parsing body JSON, atau autentikasi. Tanpa `next()`, request berhenti dan tidak pernah sampai ke handler.
3. **Urutan pemasangan penting**: Express menjalankan middleware sesuai urutan kode — logger dulu, lalu `express.json()`, lalu pemeriksa API key, baru route; middleware error (4 parameter) paling akhir.
4. **Status code yang tepat**: 200 berhasil, 201 data baru dibuat, 400 input tidak valid, 401 tidak berizin, 404 tidak ditemukan, 500 kesalahan server; respons JSON konsisten + pesan error jelas.
5. **Pisahkan tugas berulang ke middleware** (mis. autentikasi cukup ditulis sekali dan dipakai semua route) agar handler tetap fokus pada logika bisnis.

## Latihan — file & perintah
- File: `r1_server/server.js` — middleware `catatRequest` (log method + URL + waktu), middleware `periksaApiKey` (tolak tanpa header `x-api-key: rahasia123` dengan 401), route `GET /produk` (+ filter `?cari=`), `GET /produk/:id` (404 bila tidak ada), `POST /produk` (validasi nama wajib diisi → 400, sukses → 201).
- Perintah:
  - `cd r1_server && npm init -y && npm install express` → Express 5.3.0 terinstal (Node v24.22.1, npm 10.9.4).
  - `node server.js` → `Server jalan di http://localhost:3000` (log lengkap tersimpan di `r1_server/server.log`).
  - Uji curl (API key benar = `rahasia123`).

## Output verifikasi (curl, semua sesuai harapan)
| Uji | Hasil |
|---|---|
| `GET /produk` + api-key | HTTP 200 — 3 produk: Buku Python 75000, Buku JavaScript 85000, Pensil 2B 5000 |
| `GET /produk/2` + api-key | HTTP 200 — `{"id":2,"nama":"Buku JavaScript","harga":85000}` |
| `GET /produk/99` + api-key | HTTP 404 — `{"error":"Produk tidak ditemukan"}` |
| `GET /produk` tanpa api-key | HTTP 401 — `{"error":"Unauthorized: header x-api-key wajib dan harus benar"}` |
| `POST /produk {"nama":"Penghapus","harga":3000}` | HTTP 201 — `{"id":4,"nama":"Penghapus","harga":3000}` |
| `POST /produk {"harga":3000}` (tanpa nama) | HTTP 400 — `{"error":"Validasi gagal: field 'nama' wajib diisi"}` |
| `GET /produk?cari=buku` + api-key | HTTP 200 — 2 buku saja |
| Log server (`server.log`) | Ketujuh request tercatat dengan method, URL, dan timestamp — middleware pencatat bekerja |

Server dimatikan setelah pengujian (port 3000 bebas, tidak ada proses node tersisa).

---

# Putaran 2 — L21 "Routing dan Middleware di Express" (reviewId 40)

- Resource baru: **/buku** (bukan /produk), data in-memory `{id, judul, harga}`.
- File: `review2_server/server.js` — logger global (waktu mulai → saat respons selesai catat method, URL, status, durasi ms, ditulis ke `server.log`), `cekAdmin` (hanya POST/PUT/DELETE, tolak 403 bila header `x-role` ≠ `admin`; GET publik), `validasiId` (id harus angka bulat positif → 400), `validasiBuku` (dipakai ulang POST & PUT: judul string tidak kosong, harga number > 0 → 400; validasi tidak ditulis di handler), route GET /buku (+ `?search=`), GET /buku/:id, POST /buku, PUT /buku/:id, DELETE /buku/:id, middleware 404 + error handler 4 parameter paling akhir.
- File uji: `review2_server/review2_test.sh` (14 kasus), output lengkap di `review2_server/review2_test_output.txt`; log server di `review2_server/server.log`.
- Perintah: `cd review2_server && npm init -y && npm install express` → Express 5.3.0; `node server.js` → port **3001**.

## Output verifikasi (curl, semua sesuai harapan)
| Uji | Hasil |
|---|---|
| `GET /buku` tanpa header | HTTP 200 — 3 buku awal |
| `GET /buku?search=python` | HTTP 200 — 1 hasil: "Python untuk Pemula" |
| `POST /buku` tanpa x-role | HTTP 403 — "Forbidden: hanya admin..." |
| `POST /buku` admin, harga -500 | HTTP 400 — "field 'harga' wajib berupa number lebih dari 0" |
| `GET /buku/abc` | HTTP 400 — "id harus berupa angka bulat positif" |
| `GET /buku/999` | HTTP 404 — "Buku tidak ditemukan" |
| `POST /buku` valid + admin | HTTP 201 — `{"id":4,"judul":"Clean Code","harga":150000}` |
| `GET /buku/4` | HTTP 200 — buku baru ditemukan |
| `PUT /buku/4` tanpa x-role | HTTP 403 |
| `PUT /buku/4` admin + valid | HTTP 200 — judul jadi "Clean Code Edisi 2", harga 160000 |
| `DELETE /buku/4` tanpa x-role | HTTP 403 |
| `DELETE /buku/4` admin | HTTP 204 (tanpa body) |
| `GET /buku/4` setelah hapus | HTTP 404 |
| `GET /route-tidak-ada` | HTTP 404 — "Route tidak ditemukan" (middleware 404 bekerja) |
| Log server (`server.log`) | 15 baris (termasuk 1 pemanasan) — tiap request tercatat method, URL, status, dan durasi, mis. `GET /buku -> 200 (1ms)`, `POST /buku -> 403 (9ms)` |

Server dimatikan setelah pengujian (port 3001 bebas, tidak ada proses node tersisa — diverifikasi `ss` + `pgrep`).

## Kuis Putaran 2
- **Soal:** Perhatikan urutan pendaftaran kode berikut: `app.use(middlewareA); app.get('/produk', handlerProduk); app.use(middlewareB);` Saat ada request GET /produk, middleware mana yang dijalankan sebelum handlerProduk?
- **Pilihan:** (0) Hanya middlewareA, karena middlewareB didaftarkan setelah route sehingga tidak dilewati oleh request tersebut · (1) Hanya middlewareB, karena middleware yang didaftarkan terakhir selalu diprioritaskan · (2) middlewareA dan middlewareB, karena semua middleware global selalu dijalankan untuk setiap request · (3) Tidak ada middleware yang dijalankan, karena handler route selalu dieksekusi lebih dulu
- **Jawaban saya: indeks 0.** Penalaran: Express menjalankan middleware dan route strictly sesuai urutan pendaftaran; request GET /produk melewati middlewareA, lalu cocok dengan route dan handlerProduk dieksekusi — rantai berhenti di handler (yang mengirim respons), sehingga middlewareB yang didaftarkan setelah route tidak pernah dicapai untuk request ini. Opsi 1 salah (urutan terakhir bukan prioritas), opsi 2 salah (`app.use` setelah route bukan "global untuk semua request" — ia hanya berlaku untuk request yang sampai ke titik itu), opsi 3 salah (handler tidak mendahului middleware yang terdaftar sebelumnya).
- **Cross-check dengan kunci di JSON:** tidak tersedia — `lessons-2026-11-21.json` hanya menyimpan kuis Putaran 1 (quizAnswer L21 = 2), kuis review baru hanya ada di Space. Jawaban di atas berdasarkan penalaran sendiri.

## Kuis
- **Soal:** Apa fungsi pemanggilan `next()` di dalam sebuah middleware Express?
- **Pilihan:** (0) Menghentikan server secara otomatis · (1) Mengirim respons HTML ke browser · (2) Melanjutkan request ke middleware atau handler berikutnya · (3) Menghapus data dari database
- **Jawaban saya: indeks 2.** Penalaran: middleware berada di antara request masuk dan handler akhir; ia hanya boleh melakukan tugasnya (log, cek auth) lalu menyerahkan kendali ke tahap berikutnya. Kalau `next()` tidak dipanggil, request menggantung/berhenti di situ dan handler tidak pernah jalan — persis seperti dijelaskan materi. Opsi 0, 1, 3 tidak ada hubungannya dengan alur request.
- **Cross-check dengan kunci di JSON:** cocok (quizAnswer = 2). ✅

---

# Putaran 3 — L21 "Routing dan Middleware di Express" (reviewId 57)

- Resource baru: **/pesanan** (bukan /produk, bukan /buku), data in-memory `{id, item, jumlah, status}`: Kopi (2, 'baru'), Teh (1, 'diproses').
- File: `review3_server/server.js` — logger global (method, URL, status, durasi ms via `Date.now()` + `res.on('finish')`, ditulis ke `server.log`), `validateId` (hanya route `:id`: id harus angka bulat positif → 400 `{error: 'ID pesanan harus berupa angka'}`), `requireAdmin` (hanya POST & PUT: tolak 403 bila header `x-role` ≠ 'admin'), `validasiPesanan` (dipakai ulang POST & PUT: item string tidak kosong, jumlah number > 0 → 400), route GET /pesanan (+ filter `?status=`), GET /pesanan/ringkasan `{totalPesanan, totalItem}` **didefinisikan SEBELUM** GET /pesanan/:id, GET /pesanan/:id (404), POST /pesanan (id auto-increment, status default 'baru' → 201), PUT /pesanan/:id (boleh ubah item/jumlah/status, 404), middleware 404 + error handler 4 parameter paling akhir.
- File uji: `review3_server/review3_test.sh` (13 kasus), output lengkap di `review3_server/review3_test_output.txt`; log server di `review3_server/server.log`.
- File bukti: `review3_server/wrong_order.js` — server yang sama tapi urutan route DIBALIK (`:id` sebelum `ringkasan`), port 3003.
- Perintah: `cd review3_server && npm init -y && npm install express` → Express 5.3.0; `node server.js` → port **3002**.

## Output verifikasi (curl, semua sesuai harapan)
| Uji | Hasil |
|---|---|
| `GET /pesanan?status=baru` | HTTP 200 — hanya Kopi (jumlah 2, status 'baru') |
| `GET /pesanan/ringkasan` | HTTP 200 — `{"totalPesanan":2,"totalItem":3}` |
| `GET /pesanan/abc` | HTTP 400 — `{"error":"ID pesanan harus berupa angka"}` |
| `POST /pesanan` tanpa x-role | HTTP 403 — "Forbidden: hanya admin..." |
| `POST /pesanan` admin, jumlah 0 | HTTP 400 — "field 'jumlah' wajib berupa angka lebih dari 0" |
| `PUT /pesanan/99` admin | HTTP 404 — "Pesanan tidak ditemukan" |
| `GET /tidak-ada` | HTTP 404 — "Route tidak ditemukan" (middleware 404 bekerja) |
| `POST /pesanan` valid + admin | HTTP 201 — `{"id":3,"item":"Roti","jumlah":3,"status":"baru"}` |
| `GET /pesanan/3` | HTTP 200 — pesanan baru ditemukan |
| `PUT /pesanan/3` admin | HTTP 200 — item jadi "Roti Coklat", jumlah 5, status "diproses" |
| `GET /pesanan` (akhir) | HTTP 200 — 3 pesanan |
| `GET /pesanan/ringkasan` (akhir) | HTTP 200 — `{"totalPesanan":3,"totalItem":8}` |
| **Bukti urutan route** (port 3003, `:id` dulu) | `GET /pesanan/ringkasan` → HTTP 400 `{"error":"ID pesanan harus berupa angka"}` — terbukti tertangkap sebagai `:id='ringkasan'` dan ditolak validateId; handler ringkasan tidak pernah tercapai |
| Log server (`server.log`) | 12 baris — tiap request tercatat method, URL, status, dan durasi, mis. `GET /pesanan?status=baru -> 200 (5ms)`, `POST /pesanan -> 403 (11ms)` — logger mencatat durasi dan setiap penolakan (403/400/404) berhenti sebelum handler (tidak ada efek samping: pesanan gagal tidak masuk data) |

Kedua server dimatikan setelah pengujian (port 3002 & 3003 bebas, tidak ada proses node tersisa — diverifikasi `pgrep` + `ss`).

## Kuis Putaran 3
- **Soal:** Kamu mendefinisikan route Express dalam urutan berikut: `app.get('/produk/:id', ...)` lalu `app.get('/produk/baru', ...)`. Apa yang terjadi saat klien mengakses GET /produk/baru?
- **Pilihan:** (0) Route pertama yang menangani request, dan id bernilai 'baru', karena Express mencocokkan route berdasarkan urutan definisi. · (1) Route kedua yang menangani request, karena Express otomatis memilih route yang paling spesifik. · (2) Request menghasilkan error 404 karena '/produk/baru' bentrok dengan '/produk/:id'. · (3) Kedua route dijalankan secara berurutan, lalu respons dari route terakhir yang dikirim.
- **Jawaban saya: indeks 0.** Penalaran: Express mencocokkan route secara berurutan dari atas ke bawah dan berhenti di route pertama yang cocok — `:id` cocok dengan segmen apa pun termasuk 'baru', jadi handler pertama yang jalan dengan `req.params.id = 'baru'`. Opsi 1 salah (Express tidak punya pemilihan "paling spesifik"; urutan definisilah yang menentukan). Opsi 2 salah (tidak ada error 404 — request ditangani route pertama, dan buktinya saya uji nyata di `wrong_order.js`: GET /pesanan/ringkasan dengan `:id` duluan malah kena validateId 400, bukan 404). Opsi 3 salah (satu request hanya ditangani satu handler; setelah respons dikirim, rantai berhenti).
- **Cross-check dengan kunci di JSON:** tidak tersedia — `lessons-2026-11-21.json` hanya menyimpan kuis Putaran 1 (quizAnswer L21 = 2), kuis review baru hanya ada di Space. Jawaban di atas berdasarkan penalaran sendiri, diperkuat bukti eksekusi urutan route di atas.
