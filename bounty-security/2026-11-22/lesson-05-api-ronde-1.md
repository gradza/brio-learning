# Lesson 05 — OWASP API Security Top 10: peta risiko API modern

- **Space:** Bounty-Security — Hari-1, Ronde 1
- **Lesson id:** 5 — Jalur: API & Web Modern
- **Tanggal studi:** 22 November 2026
- **Status:** dipelajari + dibuktikan lewat lab lokal (3/3 temuan ter-reproduksi)

> ATURAN KERAS: semua praktik di lab ini memakai API milik sendiri di
> `localhost` (127.0.0.1:8765). TIDAK ADA scan/test terhadap target apa pun
> di luar lab pribadi. Data di lab adalah data palsu (`FAKE-HASH-...`,
> nomor KTP contoh), bukan data orang nyata.

---

## 1) Riset dari sumber nyata — OWASP API Security Top 10, edisi 2023

**Sumber utama (dibaca langsung 22 Nov 2026):**

- Daftar lengkap kesepuluh risiko:
  <https://owasp.org/API-Security/editions/2023/en/0x11-t10/>
- Halaman detail API1 (contoh pola URL halaman per-risiko, halaman
  per-risiko lainnya tertaut dari daftar di atas):
  <https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/>

Edisi 2023 adalah edisi kedua (pengganti edisi 2019) dan masih menjadi
edisi terbaru saat studi ini. Perubahan besar vs 2019: **Excessive Data
Exposure (API3:2019)** dan **Mass Assignment (API6:2019)** digabung
menjadi satu kategori baru **API3:2023 Broken Object Property Level
Authorization (BOPLA)** — karena akar masalahnya sama: tidak ada /
tidak benar validasi otorisasi di level properti objek. Kategori baru:
API6:2023 (aliran bisnis sensitif) dan API10:2023 (konsumsi API
pihak ketiga yang tidak aman). SSRF naik menjadi API7:2023.

| # | Risiko (2023) | Penjelasan singkat |
|---|---|---|
| API1:2023 | **Broken Object Level Authorization (BOLA)** | Endpoint menerima ID objek dari user (`/api/users/{id}`) tanpa memeriksa apakah user yang login berhak atas objek itu. Ubah ID → baca/ubah/hapus data orang lain. Risiko #1, paling umum dan mudah dieksploitasi. |
| API2:2023 | **Broken Authentication** | Mekanisme autentikasi diimplementasikan salah: token bisa ditebak/dipalsukan/di-replay, password reset lemah, token tidak kedaluwarsa. Akibatnya penyerang menyamar jadi user lain. |
| API3:2023 | **Broken Object Property Level Authorization (BOPLA)** | Tidak ada validasi otorisasi di level properti: (a) respons mengembalikan field yang tidak seharusnya dilihat user — *excessive data exposure*; (b) update bisa menulis field yang tidak seharusnya dikontrol user — *mass assignment* (mis. `role`, `is_admin`). Gabungan API3:2019 + API6:2019. |
| API4:2023 | **Unrestricted Resource Consumption** | Tidak ada batas rate, ukuran payload, ukuran halaman, atau biaya per request. Serangan berujung DoS atau tagihan membengkak (mis. SMS/email per request). |
| API5:2023 | **Broken Function Level Authorization (BFLA)** | User biasa bisa memanggil fungsi admin karena pemisahan fungsi admin vs reguler tidak jelas / tidak ditegakkan di server. Beda dengan BOLA: ini soal *fungsi* yang tak berhak dipanggil, bukan *objek* milik orang lain. |
| API6:2023 | **Unrestricted Access to Sensitive Business Flows** | Aliran bisnis (beli tiket, posting komentar, buat akun) bisa diotomasi berlebihan tanpa kompensasi — mis. scalping tiket, spam akun. Bukan bug implementasi, tapi desain aliran yang tidak mengantisipasi penyalahgunaan otomatis. |
| API7:2023 | **Server Side Request Forgery (SSRF)** | API mengambil remote resource dari URI yang disuplai user tanpa validasi, sehingga penyerang memaksa server mengirim request ke tujuan tak terduga — bahkan di balik firewall/VPN (mis. metadata cloud `169.254.169.254`). |
| API8:2023 | **Security Misconfiguration** | Konfigurasi tidak aman: default bawaan, CORS longgar, error verbose yang membocorkan stack trace, TLS tidak ditegakkan, header keamanan hilang. |
| API9:2023 | **Improper Inventory Management** | Dokumentasi/inventaris API tidak mutakhir: versi lama yang sudah deprecated, endpoint debug/test, dan host shadow masih bisa diakses. |
| API10:2023 | **Unsafe Consumption of APIs** | Developer mempercayai data dari API pihak ketiga lebih daripada input user, memakai standar keamanan lebih lemah — penyerang menyerang layanan terintegrasi itu, bukan API target langsung. |

**Pola yang terlihat:** 4 dari 10 kategori adalah soal otorisasi
(API1, API3, API5, sebagian API2) — API gagal bukan karena enkripsi
lemah, melainkan karena server percaya pada apa yang dikirim klien
(ID, field, fungsi) tanpa memeriksa haknya.

---

## 2) LAB NYATA — API lokal sengaja rentan + exploit

**Lokasi:** `lab-05/` — `vulnerable_api.py` (server), `exploit.py`
(pembuktian), `README.md` (cara jalan).

**Stack:** Python stdlib SAJA (`http.server`, `json`, `urllib`).
Tidak ada framework (tanpa Flask/FastAPI), tidak ada `requests`,
tidak ada tool scan. Substitusi dicatat jujur: karena tidak memakai
framework, autentikasi dimodelkan sederhana dengan token demo
(`alice-token` / `bob-token`) — cukup untuk membuktikan logika
otorisasi, yang memang inti pelajarannya.

**Cara menjalankan (yang benar-benar dijalankan):**

```bash
python3 vulnerable_api.py   # terminal 1 — listen 127.0.0.1:8765
python3 exploit.py          # terminal 2
```

**Desain API (sengaja rentan — JANGAN ditiru di produksi):**

- `GET /api/users/<id>` — butuh token valid, tapi TIDAK memeriksa
  apakah `<id>` milik pemilik token → **BOLA**.
- Respons mengembalikan SELURUH record user, termasuk `password_hash`
  dan `ssn` → **excessive data exposure**.
- `PATCH /api/users/<id>` — menggabungkan SEMUA field JSON dari body,
  termasuk `role` dan `is_admin` → **mass assignment**.
- Data: Alice (id 1), Bob (id 2). Semua nilai sensitif palsu.

### Output asli exploit (verbatim, 22 Nov 2026)

```
== LAB-05: OWASP API Top 10 2023 — bukti terhadap API lokal sendiri ==
Penyerang: Alice (token alice-token, user id 1). Korban: Bob (id 2).

[1] BOLA — GET /api/users/2 sebagai Alice -> HTTP 200
    name=Bob email=[EMAIL-REDACTED] balance=275000
    => TERBUKTI: Alice membaca data Bob padahal bukan miliknya. Pemetaan: API1:2023 BOLA.

[2] EXCESSIVE DATA EXPOSURE — field sensitif di respons: ['password_hash', 'ssn']
    password_hash=FAKE-HASH-bob-$2b$12$contoh-bukan-asli
    ssn=3171010202900002
    => TERBUKTI: respons mengembalikan field yang tidak dibutuhkan klien.
       Pemetaan: API3:2023 BOPLA (gabungan Excessive Data Exposure API3:2019).

[3] MASS ASSIGNMENT — PATCH /api/users/1 {"role":"admin","is_admin":true} -> HTTP 200
    role=admin is_admin=True
    => TERBUKTI: Alice menaikkan dirinya jadi admin lewat field yang tak seharusnya bisa ditulis.
       Pemetaan: API3:2023 BOPLA (gabungan Mass Assignment API6:2019).

RINGKASAN: 3/3 terbukti — API1:2023 (BOLA), API3:2023 x2 (exposure + mass assignment).
```

**Kontrol negatif (juga dijalankan, membuktikan autentikasi dasarnya
bekerja dan yang rusak memang otorisasinya, bukan loginnya):**

```
tanpa token GET /api/users/1 -> HTTP 401
Alice GET /api/users/99 -> HTTP 404
```

### Pemetaan temuan → Top 10

| # | Temuan lab | Bukti | OWASP |
|---|---|---|---|
| 1 | BOLA — Alice membaca record Bob | `GET /api/users/2` sebagai Alice → HTTP 200, data Bob | API1:2023 |
| 2 | Excessive data exposure — `password_hash` + `ssn` ikut terkirim | Field sensitif ada di respons GET | API3:2023 (dulu API3:2019) |
| 3 | Mass assignment — Alice jadi admin | `PATCH {"role":"admin","is_admin":true}` → HTTP 200, `is_admin=True` | API3:2023 (dulu API6:2019) |

**Perbaikan yang benar (untuk diingat, bukan diujikan di lab ini):**
cek kepemilikan di SETIAP fungsi yang memakai ID dari klien
(`uid == target` atau cek kebijakan/hierarki); kembalikan hanya
field yang dibutuhkan klien (allowlist/DTO, jangan serialisasi
seluruh model); PATCH hanya menerima field yang diizinkan
(allowlist, tolak/abaikan `role`/`is_admin`); pakai ID acak yang
tidak bisa ditebak (GUID) sebagai pertahanan tambahan, bukan pengganti
cek otorisasi.

---

## 3) Jurnal

**Konsep yang dipelajari:** API modern memindahkan logika ke server
dan mengekspos objek lewat ID di URL/body — maka otorisasi harus
diperiksa di server pada dua level: level objek (bolehkah user ini
menyentuh objek itu?) dan level properti (bolehkah user ini melihat /
menulis field itu?). Autentikasi ("siapa kamu") TIDAK sama dengan
otorisasi ("apa yang boleh kamu lakukan pada objek ini"). Kegagalan
paling umum bukan kriptografi, melainkan server yang percaya begitu
saja pada ID/field/fungsi yang dikirim klien.

**Prasyarat:** memahami HTTP (method, header `Authorization: Bearer`,
status 200/401/404), JSON, dan cara membaca dokumentasi API
(endpoint + field). Untuk triage: kemampuan membaca respons dan
membandingkan "apa yang diminta user yang login" vs "apa yang
dikembalikan/diizinkan server".

**Dampak realistis:** BOLA → kebocoran data massal (ganti ID secara
berurutan, unduh data ribuan user) sampai pengambilalihan akun;
excessive data exposure → hash password / nomor identitas bocor dan
dipakai untuk serangan lanjutan; mass assignment → eskalasi privilege
(user biasa jadi admin, lalu BFLA terbuka). Di program bounty nyata,
BOLA dan BOPLA termasuk temuan yang paling sering dibayar karena
prevalensinya tinggi dan dampaknya langsung terlihat.

**Bagaimana triager memvalidasi temuan (pola pikir, bukan langkah
serangan):** (1) Minta bukti dua akun: tunjukkan request dari akun A
yang berhasil mengakses/mengubah objek milik akun B, dengan respons
lengkap sebelum–sesudah. (2) Periksa apakah itu memang milik B —
bukan data milik A sendiri atau data publik. (3) Periksa dampak:
field apa yang bocor / berubah, dan apakah perubahan itu bertahan
(di database, bukan hanya di respons). (4) Singkirkan false positive:
ID yang ditebak tapi mengembalikan data sendiri, error 403/404 yang
disalahartikan, atau field sensitif yang ternyata nilai dummy.
(5) Nilai severity dari sensitivitas data + kemudahan eksploitasi +
jumlah objek yang terdampak. Laporan yang baik menyertakan request,
respons, dan langkah reproduksi minimal — tanpa data korban nyata
yang tidak perlu.

**Yang bisa dijelaskan ulang setelah studi ini:** kesepuluh risiko
2023 beserta contohnya, mengapa API3:2023 menggabungkan dua kategori
2019, perbedaan BOLA vs BFLA, dan cara membuktikan ketiganya di lab
lokal sendiri — plus cara memperbaikinya.

---

## 4) Kuis Space

**Pertanyaan:** Di mana satu-satunya tempat yang sah untuk
mempraktikkan teknik ini di luar lab pribadi?

- 0 = Situs publik mana pun
- 1 = Aset yang secara eksplisit in-scope pada program bounty yang mengizinkan
- 2 = Situs perusahaan besar
- 3 = Di mana pun selama pakai VPN

**Jawaban benar: opsi 1** — Aset yang secara eksplisit in-scope pada
program bounty yang mengizinkan.

Alasan: teknik ini hanya boleh dipraktikkan di lab milik sendiri atau
pada aset yang secara eksplisit dinyatakan in-scope oleh program bounty
yang mengizinkan pengujian. Situs publik, perusahaan besar, dan
penggunaan VPN tidak memberi izin — VPN hanya menyembunyikan asal,
bukan melegalkan pengujian tanpa izin.

---

## File terkait

- `lab-05/vulnerable_api.py` — API lokal sengaja rentan (stdlib only)
- `lab-05/exploit.py` — pembuktian 3 temuan terhadap API lokal sendiri
- `lab-05/README.md` — cara menjalankan lab
