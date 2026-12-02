# Lesson 05 — API & Web Modern, Ronde 3 (Mahir): mass assignment — dokumentasi dulu, eskalasi terbukti, perbaikan terverifikasi

- **Space:** Bounty-Security — Hari-1, Ronde 3 (Mahir)
- **Lesson id:** 5 — Jalur: API & Web Modern
- **Tanggal studi:** 22 November 2026
- **Status:** dipelajari + dibuktikan lewat lab lokal (2/2 temuan ter-reproduksi; perbaikan terverifikasi bekerja)
- **Ronde 1:** `lesson-05-api-ronde-1.md` — peta lengkap OWASP API Top 10 2023 + lab `/api/users/<id>` (Alice/Bob)
- **Ronde 2:** `lesson-05-api-ronde-2.md` — BOLA + paparan data berlebih pada `/api/v2/orders/<id>` (Citra/Dedi/Eka)

> ATURAN KERAS: semua praktik di lab ini memakai API milik sendiri di
> `localhost` (127.0.0.1:8767 dan 127.0.0.1:8768). TIDAK ADA scan/test
> terhadap target apa pun di luar lab pribadi. Data di lab adalah data
> palsu (nama/alamat contoh), bukan data orang nyata.

> SUBSTITUSI (jujur): latihan Space menyebut PortSwigger Practitioner
> lab mass assignment, tetapi lab itu butuh browser — jadi dikerjakan
> versi LOKAL-nya di API lab-05 ronde 3 (`vulnerable_api_v3.py`,
> endpoint `PATCH /api/v1/users/<id>` gaya update profil). Logika
> otorisasinya sama (server merge seluruh body tanpa allowlist), jadi
> buktinya setara untuk tujuan belajar; PortSwigger TIDAK dijalankan
> dan TIDAK diklaim sudah dikerjakan.

---

## 1) Riset — pengingat pemetaan (OWASP API Security Top 10, edisi 2023)

Sumber yang sudah dibaca di ronde 1 dan dipakai lagi di sini:

- <https://owasp.org/API-Security/editions/2023/en/0x11-t10/>
- <https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/>

Tiga kategori otorisasi yang harus dibedakan — inilah inti ronde 3:

| # | Risiko (2023) | Pertanyaan yang dijawab | Contoh |
|---|---|---|---|
| API1:2023 | **Broken Object Level Authorization (BOLA)** | *Objek mana* yang boleh diakses user ini? | Ubah ID di URL → baca pesanan milik user lain. |
| API3:2023 | **Broken Object Property Level Authorization (BOPLA)** | *Field mana* di dalam objek itu yang boleh dilihat/ditulis user ini? | Update profil sambil menyelipkan `role: admin` / `is_admin: true` → eskalasi. Gabungan API3:2019 (excessive data exposure) + API6:2019 (mass assignment). |
| API5:2023 | **Broken Function Level Authorization (BFLA)** | *Fungsi mana* yang boleh dipanggil user ini? | User biasa memanggil endpoint fungsi admin (`DELETE /api/v1/admin/users/42`) → akun terhapus tanpa cek peran. |

**Koreksi penomoran (diulang dari ronde 2 karena masih sering salah):**
mass assignment BUKAN API8 — API8:2023 adalah Security
Misconfiguration; di edisi 2023 mass assignment digabung ke
**API3:2023 BOPLA**. Di edisi 2019 mass assignment adalah API6:2019.

---

## 2) LAB NYATA — dokumentasi API dulu, lalu bukti eskalasi

**Lokasi:** `lab-05/` — `vulnerable_api_v3.py` (server rentan, port
127.0.0.1:8767), `exploit_ronde3.py` (pembuktian), `api_v3_fixed.py`
(server diperbaiki, port 127.0.0.1:8768), `exploit_ronde3_fixed.py`
(verifikasi perbaikan), `README.md` (cara jalan, ditambah bagian
Ronde 3). Output lengkap tersimpan di `exploit_ronde3_output.txt`
dan `exploit_ronde3_fixed_output.txt`.

**Stack:** Python stdlib SAJA (`http.server`, `json`, `urllib`). Tanpa
framework, tanpa `requests`, tanpa tool scan. Autentikasi dimodelkan
sederhana dengan token demo (`token-101` / `token-102` / `token-103`) —
cukup untuk membuktikan logika otorisasi, yang memang inti pelajarannya.

**Cara menjalankan (yang benar-benar dijalankan):**

```bash
python3 vulnerable_api_v3.py   # terminal 1 — listen 127.0.0.1:8767
python3 exploit_ronde3.py      # terminal 2
python3 api_v3_fixed.py        # terminal 1 — listen 127.0.0.1:8768
python3 exploit_ronde3_fixed.py # terminal 2
```

### Langkah 1 — Pelajari dokumentasi/permintaan API update profil (SEBELUM menyerang)

Endpoint: `PATCH /api/v1/users/<id>` — body JSON, header
`Authorization: Bearer <token>`. Dibaca dulu lewat
`GET /api/v1/users/101` (profil sendiri sebelum diubah):

- Field yang **sah diubah user biasa** (sesuai UI/form profil):
  `name`, `email`, `phone`, `address`.
- Field **sensitif yang seharusnya tidak bisa diubah pengguna biasa**
  (hanya admin/server): `role`, `is_admin`, `id`, `password_hash`.
- Dugaan dari membaca kode server: handler PATCH melakukan
  `USERS[target].update(data)` — merge SELURUH key body tanpa
  allowlist. Itu yang diuji pada langkah 2–3.

### Output asli exploit ronde 3 (verbatim, 22 Nov 2026)

```
== LAB-05 RONDE 3: mass assignment (latihan) + BFLA (kuis) ==
   API lokal sendiri, 127.0.0.1:8767.

[DOC] GET /api/v1/users/101 sebagai Citra -> HTTP 200
      name=Citra role=user is_admin=False
      Field sah diubah user biasa (UI profil): name, email, phone, address.
      Field sensitif (hanya admin/server): role, is_admin, id, password_hash.

[B] BFLA (kuis) — Dedi (user biasa, token-102) memanggil fungsi admin:
    DELETE /api/v1/admin/users/103 -> HTTP 200 {'deleted': 103}
    GET /api/v1/users/103 sesudahnya -> HTTP 404 (404 = akun Eka benar-benar terhapus)
    => TERBUKTI BFLA: fungsi admin bisa dipanggil user biasa, tanpa cek peran.
       Pemetaan: API5:2023 BFLA. Bukan BOLA (bukan soal objek milik siapa),
       bukan BOPLA (bukan soal properti objek).

[A] MASS ASSIGNMENT (latihan) — Citra (user biasa, token-101):
    [kontrol] PATCH {"name":"Citra Baru"} -> HTTP 200 role=user is_admin=False (field sah saja -> role tetap user, benar)
    [serang] PATCH {"role":"admin","is_admin":true} -> HTTP 200
             role=admin is_admin=True
    [persistensi] GET /api/v1/users/101 -> HTTP 200 role=admin is_admin=True (perubahan TERSIMPAN, bukan hanya di respons)
    => TERBUKTI: pengguna biasa menjadi admin. Pemetaan: API3:2023 BOPLA
       (dulu API6:2019 Mass Assignment).

[kontrol] token salah GET /api/v1/users/101 -> HTTP 401 (401 = auth bekerja)
[kontrol] GET /api/v1/users/999 (tidak ada) -> HTTP 404 (404 = ID tak dikenal ditolak)

RINGKASAN: 2/2 terbukti — API3:2023 BOPLA (mass assignment, Citra jadi admin) + API5:2023 BFLA (Dedi hapus akun Eka via fungsi admin).
```

**Yang dibandingkan per langkah:** kontrol PATCH hanya `{"name": ...}`
→ HTTP 200, `role` tetap `user`, `is_admin` tetap `False` — jadi
endpointnya sendiri berfungsi normal untuk field sah. Serangan PATCH
`{"role":"admin","is_admin":true}` dengan token yang sama → HTTP 200,
`role=admin`, `is_admin=True`, dan GET ulang membuktikan perubahan
TERSIMPAN di server (bukan sekadar gema respons). Kontrol negatif
membuktikan autentikasi dasarnya bekerja (token salah → 401, ID tak
ada → 404); yang rusak memang otorisasi di level properti. Urutan
sengaja dipisah: BFLA diuji dulu dengan Dedi yang MASIH user biasa,
lalu mass assignment dengan Citra — supaya kedua temuan tidak saling
menopang dan masing-masing berdiri sendiri.

### Perbaikan dibuktikan bekerja (bukan sekadar ditulis)

Server `api_v3_fixed.py` (port 8768) menerapkan: (1) allowlist field
pada PATCH — hanya `name, email, phone, address` yang diterapkan,
key lain diabaikan; (2) cek peran di server pada DELETE admin — hanya
`role == "admin"` yang boleh, user biasa → 403; (3) PATCH hanya untuk
profil sendiri (`uid == target`, kalau bukan → 403); (4) DTO pada
respons — `password_hash` tidak pernah dikembalikan. Output asli
`exploit_ronde3_fixed.py` (verbatim):

```
== LAB-05 RONDE 3 (FIXED): serangan yang sama vs server yang diperbaiki ==

[B-fix] DELETE /api/v1/admin/users/103 sebagai Dedi (user biasa) -> HTTP 403 {'error': 'forbidden: admin only'}
         GET /api/v1/users/103 sesudahnya -> HTTP 200 (200 = Eka TIDAK terhapus, perbaikan bekerja)

[A-fix] PATCH {"role":"admin","is_admin":true} sebagai Citra -> HTTP 200
         role=user is_admin=False (tetap user/False = field sensitif diabaikan)
         PATCH {"name":"Citra Baru"} -> HTTP 200 name=Citra Baru (field sah tetap bisa diubah)
         GET profil -> password_hash ikut terkirim? False (False = DTO bekerja)

RINGKASAN: perbaikan bekerja — mass assignment ditolak (field diabaikan), BFLA ditolak (403), field sah tetap berfungsi.
```

### Pemetaan temuan → OWASP API Top 10 2023

| # | Temuan lab ronde 3 | Bukti | OWASP |
|---|---|---|---|
| 1 | Mass assignment — pengguna biasa jadi admin | `PATCH /api/v1/users/101 {"role":"admin","is_admin":true}` sebagai token-101 → HTTP 200, `is_admin=True`, tersimpan (GET ulang) | API3:2023 BOPLA |
| 2 | BFLA — user biasa memanggil fungsi admin | `DELETE /api/v1/admin/users/103` sebagai token-102 → HTTP 200, akun Eka terhapus (GET → 404) | API5:2023 BFLA |

---

## 3) Jurnal — laporan mini ala bug bounty (10 baris)

1. **Judul:** Mass assignment pada update profil — pengguna biasa bisa menjadi admin (API3:2023 BOPLA).
2. **Akar masalah:** handler `PATCH /api/v1/users/<id>` melakukan `USERS[target].update(data)` — merge seluruh body JSON tanpa allowlist field dan tanpa validasi peran di server, sehingga klien menentukan sendiri field apa yang ditulis.
3. **Request kunci:** `PATCH /api/v1/users/101` sebagai Citra (token-101, pengguna biasa) dengan body `{"role":"admin","is_admin":true}`.
4. **Respons kunci:** HTTP 200 dengan `role=admin`, `is_admin=True`; GET ulang `/api/v1/users/101` mengonfirmasi perubahan tersimpan, bukan sekadar gema respons.
5. **Kontrol pembanding:** PATCH hanya `{"name":"Citra Baru"}` juga HTTP 200 tetapi `role` tetap `user` — jadi endpoint normal untuk field sah, dan yang bocor hanya field sensitif yang diselipkan.
6. **Pemetaan:** OWASP API Security Top 10 2023 = **API3:2023 Broken Object Property Level Authorization (BOPLA)** — sisi mass assignment (dulu API6:2019).
7. **Bukan API1 BOLA:** yang diserang adalah profil SENDIRI (objek yang memang hak Citra), bukan objek milik pengguna lain — tidak ada soal "objek mana yang boleh diakses".
8. **Bukan API5 BFLA:** yang dipakai adalah fungsi update profil biasa yang memang boleh dipanggil pengguna biasa — bukan fungsi admin yang dipanggil tanpa hak; eskalasinya lewat properti, bukan lewat fungsi.
9. **Dampak bila terjadi di program nyata yang in-scope:** pengguna biasa menjadi admin lalu bisa memanggil semua fungsi admin (lihat temuan BFLA ronde 3: hapus akun, dan seterusnya) — pengambilalihan penuh otorisasi, bukan sekadar ubah nama.
10. **Rekomendasi perbaikan:** allowlist field yang boleh ditulis pada PUT/PATCH (hanya `name, email, phone, address`; tolak/abaikan `role, is_admin, password_hash, id`), DTO untuk respons (jangan serialisasi seluruh record), dan validasi di server — jangan pernah percaya field dari body klien; perbaikan ini sudah dibuktikan bekerja pada `api_v3_fixed.py` (PATCH sensitif diabaikan, field sah tetap berfungsi).

---

## 4) Kuis Space (dijawab + diverifikasi di lab — kasus BERBEDA dari latihan)

**Pertanyaan:** Login sebagai pengguna biasa di toko online; menemukan
endpoint `DELETE /api/v1/admin/users/42` yang tidak muncul di UI;
mengirim request itu dengan token pengguna biasa → akun berhasil
terhapus, server 200 OK tanpa memeriksa peranmu. Menurut OWASP API
Security Top 10 (2023), kategori apa?

**Jawaban benar: opsi 1 — API5:2023 Broken Function Level Authorization / BFLA**
(fungsi admin yang bisa dipanggil pengguna biasa).

**Verifikasi di lab ronde 3 (bukan hafalan):** langkah [B] pada output
di atas adalah skenario kuis itu persis — Dedi (token-102, pengguna
biasa, MASIH user biasa saat itu) mengirim
`DELETE /api/v1/admin/users/103` → HTTP 200 `{'deleted': 103}`, dan
GET ulang `/api/v1/users/103` → HTTP 404, membuktikan akun Eka
benar-benar terhapus. Endpointnya memang bernama `/admin/` dan tidak
muncul di UI pengguna biasa — sama seperti skenario kuis.

**Mengapa ini BFLA dan bukan yang lain:**

- **BFLA (benar):** yang dilanggar adalah *fungsi* — endpoint
  `DELETE /api/v1/admin/users/<id>` adalah fungsi admin (menghapus
  akun pengguna lain), dan server tidak pernah memeriksa peran
  pemanggil. Tokennya valid, objeknya memang bisa dihapus oleh admin —
  yang salah adalah *siapa* yang boleh memanggil fungsi itu.
- **Bukan BOLA (API1):** BOLA soal *objek mana* yang boleh diakses —
  misalnya membaca pesanan milik pengguna lain lewat ID yang diubah.
  Di sini tidak ada soal kepemilikan objek: akun 42/103 memang objek
  yang sah dihapus oleh admin; masalahnya pemanggilnya bukan admin.
  Mengganti ID target pun tidak mengubah sifat temuan ini.
- **Bukan BOPLA (API3):** BOPLA soal *properti* di dalam objek —
  field apa yang boleh dilihat/ditulis (mis. menyelipkan
  `role: admin` di body PATCH, seperti latihan ronde 3). Di sini tidak
  ada properti yang dibaca atau ditulis secara berlebih; yang terjadi
  adalah pemanggilan satu fungsi utuh yang seharusnya terlarang.

**Jangan disamakan dengan latihan:** latihan ronde 3 (mass assignment,
API3 BOPLA) menyerang profil SENDIRI lewat properti di body PATCH;
kuis ini (BFLA, API5) menyerang fungsi admin lewat endpoint DELETE.
Keduanya sama-sama soal otorisasi yang tidak ditegakkan di server,
tetapi pada level yang berbeda — properti vs fungsi — dan pemetaannya
pun berbeda.

---

## File terkait

- `lab-05/vulnerable_api_v3.py` — API v3 lokal sengaja rentan (port 8767)
- `lab-05/exploit_ronde3.py` — pembuktian ronde 3 (mass assignment + BFLA)
- `lab-05/exploit_ronde3_output.txt` — output asli exploit ronde 3
- `lab-05/api_v3_fixed.py` — API v3 versi diperbaiki (port 8768: allowlist + cek peran + DTO)
- `lab-05/exploit_ronde3_fixed.py` — verifikasi perbaikan (serangan sama vs server diperbaiki)
- `lab-05/exploit_ronde3_fixed_output.txt` — output asli verifikasi perbaikan
- `lab-05/README.md` — cara menjalankan lab (ditambah bagian Ronde 3)
- `lesson-05-api-ronde-1.md` — peta lengkap OWASP API Top 10 2023 + lab `/api/users/<id>`
- `lesson-05-api-ronde-2.md` — BOLA + paparan data berlebih pada `/api/v2/orders/<id>`
