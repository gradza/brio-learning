# Lesson 05 — API & Web Modern, Ronde 2: BOLA + paparan data berlebih (sudut serang berbeda)

- **Space:** Bounty-Security — Hari-1, Ronde 2
- **Lesson id:** 5 — Jalur: API & Web Modern
- **Tanggal studi:** 22 November 2026
- **Status:** dipelajari + dibuktikan lewat lab lokal (3/3 temuan ter-reproduksi)
- **Ronde 1:** `lesson-05-api-ronde-1.md` — peta lengkap OWASP API Top 10 2023 + lab `/api/users/<id>` (Alice/Bob)

> ATURAN KERAS: semua praktik di lab ini memakai API milik sendiri di
> `localhost` (127.0.0.1:8766). TIDAK ADA scan/test terhadap target apa pun
> di luar lab pribadi. Data di lab adalah data palsu (nama/alamat/kartu
> contoh), bukan data orang nyata.

> SUBSTITUSI (jujur): latihan Space menyebut crAPI / PortSwigger
> Practitioner lab, tetapi keduanya butuh browser/Docker — jadi dikerjakan
> versi LOKAL-nya di API lab-05 ronde 1 yang diperluas: endpoint baru
> bergaya `/api/v2/orders/<id>` dengan pengguna `user_id=101` dan token
> sendiri. Logika otorisasinya sama (ID dari klien, cek kepemilikan di
> server), jadi buktinya setara untuk tujuan belajar; crAPI/PortSwigger
> TIDAK dijalankan dan TIDAK diklaim sudah dikerjakan.

---

## 1) Riset — pengingat dari ronde 1 (OWASP API Security Top 10, edisi 2023)

Sumber yang sudah dibaca di ronde 1 dan dipakai lagi di sini:

- <https://owasp.org/API-Security/editions/2023/en/0x11-t10/>
- <https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/>

Yang relevan untuk ronde 2 (sudut serang berbeda — enumerasi ID pesanan,
bukan profil user):

| # | Risiko (2023) | Inti |
|---|---|---|
| API1:2023 | **Broken Object Level Authorization (BOLA)** | Endpoint menerima ID objek dari klien tanpa memeriksa apakah objek itu milik user yang login. Ubah ID → baca data orang lain. |
| API3:2023 | **Broken Object Property Level Authorization (BOPLA)** | Tidak ada validasi otorisasi di level properti: (a) respons mengembalikan field yang tidak seharusnya dilihat user — *excessive data exposure* (dulu API3:2019); (b) update bisa menulis field yang tidak seharusnya dikontrol user — *mass assignment* (dulu API6:2019). |

**Koreksi penomoran (penting, dicatat jujur):** brief latihan menulis
"API8 Mass Assignment", tetapi itu TIDAK cocok dengan edisi mana pun —
di edisi 2023 mass assignment digabung ke **API3:2023 BOPLA**, dan
**API8:2023 adalah Security Misconfiguration** (di edisi 2019 mass
assignment adalah API6:2019, API8:2019 adalah Injection). Di file ini
dipakai pemetaan 2023 yang benar: BOLA = API1:2023; excessive data
exposure dan mass assignment = API3:2023. Perbedaan BOLA vs BOPLA:
BOLA soal *objek mana* yang boleh diakses; BOPLA soal *field mana*
di dalam objek itu yang boleh dilihat/ditulis.

---

## 2) LAB NYATA — API v2 lokal sengaja rentan + exploit ronde 2

**Lokasi:** `lab-05/` — `vulnerable_api_v2.py` (server, port 127.0.0.1:8766),
`exploit_ronde2.py` (pembuktian), `README.md` (cara jalan, ditambah
bagian Ronde 2).

**Stack:** Python stdlib SAJA (`http.server`, `json`, `urllib`). Tanpa
framework, tanpa `requests`, tanpa tool scan. Autentikasi dimodelkan
sederhana dengan token demo (`token-101` / `token-102` / `token-103`) —
cukup untuk membuktikan logika otorisasi, yang memang inti pelajarannya.

**Cara menjalankan (yang benar-benar dijalankan):**

```bash
python3 vulnerable_api_v2.py   # terminal 1 — listen 127.0.0.1:8766
python3 exploit_ronde2.py      # terminal 2
```

**Desain API (sengaja rentan — JANGAN ditiru di produksi):**

- Pengguna: Citra id 101 (penguji, pengguna biasa), Dedi id 102, Eka id 103.
- Pesanan: 5001 milik 101; 5000 & 5002 milik 102; 5003 milik 103.
  ID berurutan dan bisa ditebak — sengaja, untuk latihan enumerasi.
- `GET /api/v2/orders/<id>` — butuh token valid, tapi TIDAK memeriksa
  apakah order milik pemilik token → **BOLA**.
- Respons mengembalikan SELURUH record order, termasuk `card_number`
  (palsu), `cost_price`, `internal_note`, `owner_phone`,
  `shipping_address` — field yang tidak ditampilkan UI → **excessive
  data exposure**.
- `PUT /api/v2/orders/<id>` — menggabungkan SEMUA field JSON dari body,
  termasuk `total`, `status`, `user_id` → **mass assignment**.
- `PATCH /api/v2/users/<id>` — menggabungkan SEMUA field JSON dari body,
  termasuk `role` dan `is_admin` → **mass assignment** (eskalasi privilege).

### Output asli exploit ronde 2 (verbatim, 22 Nov 2026)

```
== LAB-05 RONDE 2: BOLA + paparan data berlebih + mass assignment ==
   API lokal sendiri, 127.0.0.1:8766. Penguji: Citra (user_id=101).

[0] KONTROL — GET /api/v2/orders/5001 (milik sendiri) -> HTTP 200
    owner=Citra total=250000 status=paid

[1] BOLA — ubah ID tanpa ubah token (token tetap token-101):
    +1  -> 5002: GET /api/v2/orders/5002 -> HTTP 200 | owner=Dedi (user_id=102) total=1250000 status=shipped
         => TERBUKTI BOLA: pesanan milik user 102 (Dedi) bisa dibaca user 101.
    -1  -> 5000: GET /api/v2/orders/5000 -> HTTP 200 | owner=Dedi (user_id=102) total=85000 status=paid
         => TERBUKTI BOLA: pesanan milik user 102 (Dedi) bisa dibaca user 101.
    acak -> 5003: GET /api/v2/orders/5003 -> HTTP 200 | owner=Eka (user_id=103) total=3200000 status=processing
         => TERBUKTI BOLA: pesanan milik user 103 (Eka) bisa dibaca user 101.

[2] EXCESSIVE DATA EXPOSURE — GET /api/v2/orders/5002 (milik Dedi) -> HTTP 200
    field sensitif yang ikut terkirim padahal tidak ditampilkan UI: ['card_number', 'cost_price', 'internal_note', 'owner_phone', 'shipping_address']
    card_number=FAKE-CARD-4111-1111-1111-1111
    cost_price=700000
    internal_note=CONTOH: pelanggan prioritas, jangan kenakan ongkir
    owner_phone=+62-813-0000-0102
    shipping_address=Jl. Kenanga No. 22, Bandung (CONTOH)
    => TERBUKTI: nama+alamat+telepon+total terlihat, PLUS nomor kartu palsu,
       harga modal & catatan internal ikut bocor. Pemetaan: API3:2023 BOPLA
       (dulu API3:2019 Excessive Data Exposure).

[kontrol] tanpa token valid GET /api/v2/orders/5001 -> HTTP 401 (401 = auth bekerja)
[kontrol] GET /api/v2/orders/5999 (tidak ada) -> HTTP 404 (404 = ID tak dikenal ditolak)

[3a] MASS ASSIGNMENT (order) — PUT /api/v2/orders/5001 {"status":"refunded","total":1} -> HTTP 200
     status=refunded total=1 (semula paid / 250000)
     => TERBUKTI: field harga & status yang bukan hak user bisa ditulis.

[3b] MASS ASSIGNMENT (user) — PATCH /api/v2/users/101 {"role":"admin","is_admin":true} -> HTTP 200
     role=admin is_admin=True
     => TERBUKTI: pengguna biasa menaikkan dirinya jadi admin.
     Pemetaan: API3:2023 BOPLA (dulu API6:2019 Mass Assignment).
     CATATAN: di OWASP API Top 10 2023 mass assignment BUKAN API8 —
     API8:2023 adalah Security Misconfiguration; mass assignment
     digabung ke API3:2023 BOPLA bersama excessive data exposure.

RINGKASAN: 3/3 terbukti — API1:2023 (BOLA, 3 ID tetangga), API3:2023 (exposure 5 field + mass assignment 2 endpoint).
```

**Yang dibandingkan per langkah (tanpa mengubah token):** pesanan
sendiri 5001 → HTTP 200, owner Citra (101), total 250.000. Lalu
+1 → 5002 → HTTP 200, owner Dedi (102), total 1.250.000, status
shipped; −1 → 5000 → HTTP 200, owner Dedi (102), total 85.000;
acak → 5003 → HTTP 200, owner Eka (103), total 3.200.000. Ketiganya
mengembalikan data pengguna LAIN dengan token yang sama — jadi
bukan soal token salah, melainkan server tidak pernah memeriksa
kepemilikan objek. Kontrol negatif membuktikan autentikasi dasarnya
bekerja (token salah → 401, ID tak ada → 404); yang rusak memang
otorisasinya.

### Pemetaan temuan → OWASP API Top 10 2023

| # | Temuan lab ronde 2 | Bukti | OWASP |
|---|---|---|---|
| 1 | BOLA — Citra (101) membaca pesanan Dedi (102) & Eka (103) | `GET /api/v2/orders/5002`, `5000`, `5003` sebagai token-101 → HTTP 200, data orang lain | API1:2023 |
| 2 | Excessive data exposure — 5 field sensitif ikut terkirim | `card_number`, `cost_price`, `internal_note`, `owner_phone`, `shipping_address` ada di respons GET 5002 | API3:2023 (dulu API3:2019) |
| 3 | Mass assignment — harga/status pesanan diubah | `PUT /api/v2/orders/5001 {"status":"refunded","total":1}` → HTTP 200, total 250000 → 1 | API3:2023 (dulu API6:2019) |
| 4 | Mass assignment — pengguna biasa jadi admin | `PATCH /api/v2/users/101 {"role":"admin","is_admin":true}` → HTTP 200, `is_admin=True` | API3:2023 (dulu API6:2019) |

**Mengapa otorisasi objek gagal:** server hanya memeriksa *apakah
token valid* (autentikasi), lalu langsung memakai ID dari URL/body
sebagai kunci ke database tanpa satu pun pemeriksaan *apakah objek
itu milik pemegang token*. ID berurutan (5000–5003) membuat enumerasi
trivial: +1/−1/acak semuanya berhasil karena tidak ada pengecualian.
Kegagalan yang sama di level properti: respons memakai serialisasi
seluruh record, dan update memakai merge seluruh body — server
percaya penuh pada apa yang dikirim klien.

**Perbaikan konkret (untuk diingat):** (1) cek kepemilikan objek di
server pada SETIAP endpoint yang memakai ID dari klien — tolak
dengan 403/404 bila `order.user_id != uid` (atau cek kebijakan
peran), jangan andalkan ID yang sulit ditebak; (2) whitelist field
yang boleh ditulis pada PUT/PATCH — tolak/abaikan `role`,
`is_admin`, `total`, `status`, `user_id` dari input user biasa;
(3) kurangi field respons — kembalikan hanya field yang dibutuhkan
UI lewat DTO/allowlist (tanpa `card_number`, `cost_price`,
`internal_note`, `password_hash`).

---

## 3) Jurnal (10 baris)

1. BOLA (API1:2023) terbukti tiga kali dari satu token: +1 ke 5002, −1 ke 5000, dan acak ke 5003 semuanya mengembalikan pesanan milik Dedi/Eka dengan HTTP 200.
2. Pesanan sendiri 5001 juga HTTP 200, jadi perbedaannya bukan token tidak valid — server memang tidak pernah membandingkan pemilik objek dengan pemegang token.
3. Paparan data berlebih (API3:2023, dulu API3:2019) terbukti pada respons 5002: lima field yang tidak ditampilkan UI ikut terkirim, termasuk nomor kartu palsu, harga modal, dan catatan internal.
4. Mass assignment (API3:2023, dulu API6:2019) terbukti dua arah: PUT order mengubah total 250.000 menjadi 1 dan status menjadi refunded, dan PATCH user mengubah role menjadi admin.
5. Koreksi penomoran: mass assignment BUKAN API8 — API8:2023 adalah Security Misconfiguration; di edisi 2023 ia digabung ke API3 BOPLA bersama excessive data exposure.
6. Akar kegagalan otorisasi objek: server hanya memeriksa autentikasi (token valid?) lalu percaya penuh pada ID dari URL dan field dari body tanpa cek kepemilikan.
7. ID berurutan membuat enumerasi trivial — tetapi mengganti ID acak (GUID) saja bukan perbaikan, karena itu hanya menyembunyikan, bukan menutup, celah otorisasi.
8. Perbaikan konkret: cek kepemilikan di server pada setiap endpoint ber-ID (tolak 403/404 bila bukan miliknya), whitelist field yang boleh ditulis, dan kurangi field respons lewat DTO.
9. Kontrol negatif menguatkan kesimpulan: token salah tetap 401 dan ID tak ada tetap 404 — yang rusak memang otorisasi, bukan login atau routing.
10. Pelajaran ronde 2 vs ronde 1: pola yang sama (percaya pada input klien) muncul di objek berbeda — profil user di ronde 1, pesanan di ronde 2 — jadi triage harus menguji ID di semua endpoint ber-ID, bukan hanya satu.

---

## 4) Kuis Space (dijawab + diverifikasi di lab)

**Pertanyaan:** `user_id=101` login, `GET /api/v2/orders/5001`
(pesanan sendiri) berhasil; ubah ke `/api/v2/orders/5002` tanpa ubah
token → dapat detail pesanan pengguna lain (nama, alamat, total).
Klasifikasi paling tepat?

**Jawaban benar: opsi 1 — Broken Object Level Authorization / API1**
(server tidak memverifikasi ID objek yang diminta memang milik
pengguna yang terautentikasi).

**Verifikasi di lab ronde 2 (bukan hafalan):** langkah [0] dan [1]
pada output di atas adalah skenario kuis itu persis — `GET
/api/v2/orders/5001` sebagai token-101 → HTTP 200 milik Citra,
lalu `GET /api/v2/orders/5002` dengan token yang sama → HTTP 200
milik Dedi (nama, alamat, total 1.250.000). Bukan API3/exposure
semata (itu soal field berlebih di respons), bukan mass assignment
(itu soal menulis field), dan bukan broken authentication (tokennya
valid dan 401 tetap bekerja untuk token salah).

---

## File terkait

- `lab-05/vulnerable_api_v2.py` — API v2 lokal sengaja rentan (port 8766)
- `lab-05/exploit_ronde2.py` — pembuktian ronde 2 (enumerasi +1/−1/acak, exposure, mass assignment)
- `lab-05/README.md` — cara menjalankan lab (ditambah bagian Ronde 2)
- `lesson-05-api-ronde-1.md` — peta lengkap OWASP API Top 10 2023 + lab `/api/users/<id>`
