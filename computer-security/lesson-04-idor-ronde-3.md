# Computer Security — Hari 1, Ronde 3 (Mahir) — Lesson 4

- **ID:** 4 — Jalur Web: Akses, Auth & Logika
- **Topik:** IDOR/BOLA — ID yang tidak bisa ditebak (UUID) tetap bocor lewat referensi publik
- **Tanggal studi:** 22 November 2026, ~10:50 WIB
- **Status:** SELESAI (Ronde 3, Mahir) — dipelajari, dibuktikan dengan lab localhost, kuis dijawab
- **Aturan keras yang dipatuhi:** TIDAK ADA scan/test terhadap target apa pun. Semua lab di `127.0.0.1`, API milik sendiri, data fiktif (`example.local`, API key demo). Teknik ini hanya dipraktikkan di lab pribadi dan — di luar lab — hanya pada aset yang secara eksplisit in-scope pada program bounty yang mengizinkan.

---

## 1. Konsep ronde 3: UUID bukan pengamanan

### 1.1 Yang dipelajari di Ronde 1–2 (rekap singkat)

IDOR/BOLA: server memakai ID dari request untuk mengambil objek **tanpa memeriksa kepemilikan** (Ronde 1: `GET /api/users/1` → `2`, HTTP 200, data bob bocor; perbaikan: satu cek ownership → 403). Ronde 2: varian redirect-leak — server menjawab 302 ke akun sendiri tapi body respons tetap berisi data carlos; browser menyembunyikan kebocoran itu, hanya RAW response yang menunjukkannya. Detail lengkap ada di `lesson-04-idor-ronde-1.md` dan `lesson-04-idor-ronde-2.md`.

### 1.2 Argumen yang dibantah ronde ini: "pakai UUID saja, tidak bisa ditebak"

Argumen itu benar separuhnya: UUID v4/v5 punya ~2^122 kemungkinan, jadi **enumerasi buta** (coba-coba satu per satu) praktis mustahil. Tapi argumen itu salah pada premisnya — penyerang tidak perlu menebak bila ID-nya **bocor dari tempat lain**. UUID adalah *identifier*, bukan *secret* dan bukan *credential*. Begitu UUID tampil di satu tempat yang bisa diakses penyerang, seluruh "ketidakbisaditebakannya" runtuh — dan tanpa cek kepemilikan, server tetap menyerahkan datanya.

Tempat UUID (atau ID "rahasia" apa pun) biasa bocor di aplikasi nyata:

1. **Halaman publik** — profil penulis blog, halaman tim, komentar, atau tautan "lihat profil" yang memakai UUID sebagai parameter (inilah yang dipakai lab ini: `/blog` menautkan nama penulis carlos ke `/my-account?id=<UUID carlos>`).
2. **Respons API lain** — daftar teman, hasil pencarian, notifikasi, atau webhook yang menyertakan UUID objek milik orang lain.
3. **Email / URL yang diteruskan** — tautan reset password, undangan, atau invoice yang berisi UUID dan diteruskan/dibagikan.
4. **JavaScript / HTML** — UUID tertanam di kode front-end, state aplikasi, atau riwayat browser.
5. **Log / referer** — UUID di URL ikut terkirim sebagai `Referer` ke pihak ketiga bila pengguna mengklik tautan keluar.

Pola umumnya sama: **satu referensi publik sudah cukup**. Tidak ada enumerasi, tidak ada brute-force — penyerang tinggal menyalin UUID dari tempat ia bocor, lalu memakainya persis seperti ID numerik di Ronde 1.

### 1.3 Akar masalahnya: hilangnya pengecekan kepemilikan, bukan ID yang mudah ditebak

Tiga kontrol di lab ini memisahkan kedua hipotesis itu dengan bersih:

| Kontrol | Hasil (vuln) | Yang dibuktikan |
|---|---|---|
| (a) wiener (login) → UUID carlos | **200 + data carlos** | Server tidak mengecek kepemilikan |
| (b) tanpa sesi (logout) → UUID carlos | 401, tanpa data | **Autentikasi ADA** — yang hilang hanya otorisasi |
| (c) wiener (login) → UUID acak (tidak ada) | 404, tanpa data | Server memeriksa **keberadaan**, bukan kepemilikan |

Kontrol (b) adalah yang paling penting: bila masalahnya "ID mudah ditebak", maka UUID carlos yang sudah diketahui pun seharusnya tetap aman — nyatanya tidak. Dan bila masalahnya "tidak ada autentikasi sama sekali", maka akses tanpa sesi pun akan berhasil — nyatanya ditolak 401. Jadi yang rusak secara spesifik adalah **otorisasi**: server tahu *siapa* peminta (wiener, terotentikasi) dan tahu *objek apa* yang diminta (akun carlos), tapi tidak pernah membandingkan keduanya. Itulah CWE-639 / OWASP A01 — dan itulah mengapa mengganti ID numerik dengan UUID, mengacak ID, atau menyembunyikan ID dari UI **tidak pernah menjadi perbaikan**. Perbaikan yang benar hanya satu: cek kepemilikan di server berdasarkan ID sesi login, pada setiap request, sebelum data apa pun ditulis ke respons.

### 1.4 Perbaikan yang benar (diterapkan di `app_uuid_fixed.py`)

1. **Cek otorisasi di server berdasarkan ID sesi login, sebelum data apa pun dibaca/dikirim.** Bila `id` yang diminta ≠ pemilik sesi → tolak 403 dengan body generik.
2. **Cek ownership SEBELUM memeriksa keberadaan objek** — supaya respons 403 vs 404 tidak menjadi oracle yang membocorkan apakah suatu UUID ada atau tidak. Efek sampingnya (terlihat di run fixed): UUID acak yang tidak ada pun dijawab 403, bukan 404 — itu disengaja.
3. **Jangan mengandalkan kerahasiaan ID.** UUID boleh tetap dipakai (bagus untuk mencegah enumerasi), tapi perlakukan sebagai identifier publik, bukan sebagai pengganti otorisasi. Idealnya endpoint `/my-account` tidak butuh parameter `id` sama sekali — server memetakan sesi → akun sendiri.
4. **Kurangi permukaan bocornya ID:** tautan publik sebaiknya memakai slug/nama publik (`/blog/author/carlos`), bukan UUID internal akun; dan jangan menaruh UUID sensitif di URL yang bisa diteruskan atau jadi `Referer`. Ini pertahanan berlapis — bukan pengganti cek ownership.
5. Log kegagalan otorisasi (pola percobaan ID terlihat di log).

---

## 2. Lab nyata (localhost, API milik sendiri)

Semua file di `lab-04/` (relatif terhadap folder hari ini):

- `app_uuid_vuln.py` — **baru di Ronde 3**: API yang SENGAJA rentan, port `127.0.0.1:8005`
- `app_uuid_fixed.py` — **baru di Ronde 3**: API yang sama + cek ownership berbasis sesi
- `exploit_uuid.py` — **baru di Ronde 3**: pembuktian (ekstrak UUID dari `/blog` + tiga kontrol)
- `exploit-uuid-output.txt` / `exploit-uuid-fixed-output.txt` — output run tersimpan
- `app_redirect_vuln.py`, `exploit_redirect.py` — dari Ronde 2 (tidak diubah); `app_vulnerable.py`, `app_fixed.py`, `exploit.py` — dari Ronde 1 (tidak diubah)

**Desain lab:** 2 user fiktif — `wiener` (UUID `1b38feec-3004-5774-bd54-5675fcc59817`, saldo 120.000) dan `carlos` (UUID `4eb83d52-b8bf-5444-80fe-b523704c871f`, saldo 980.000). UUID deterministik (uuid5 dari email fiktif) supaya setiap run memakai nilai yang sama dan bisa diulang. Login disimulasikan dengan header `X-User-Id: <UUID sesi>` (mewakili sesi login). Data fiktif (`example.local`, API key `AK-...-DEMO-...`) — bukan data asli siapa pun. Data carlos yang terbaca **hanya dipakai untuk membuktikan kebocoran**; tidak diunduh, diubah, atau dihapus di luar kebutuhan itu.

**Substitusi (dicatat jujur):** Lab PortSwigger "User ID controlled by request parameter" (`?id=wiener` → `?id=carlos`) dan lab "IDOR with unguessable IDs" membutuhkan browser dan akun PortSwigger Academy. Di sini saya mengerjakan **versi LOKAL-nya**: endpoint dan pola serangannya sama persis (parameter `id` di query string, ganti ke id orang lain, baca respons; UUID bocor lewat halaman publik), tapi servernya API Python stdlib milik sendiri di localhost, usernya fiktif (wiener/carlos), halaman publiknya `/blog` buatan sendiri, dan pembuktiannya memakai skrip `http.client` sebagai pengganti Burp Repeater — fungsinya sama untuk pembuktian ini (mengirim request dengan ID yang diubah, membaca status + body mentah). Tidak ada klaim memakai PortSwigger/Burp atau menguji situs PortSwigger.

**Perintah yang dijalankan** (22 Nov 2026 ~10:50 WIB):

```bash
python3 app_uuid_vuln.py &   # server di 127.0.0.1:8005
python3 exploit_uuid.py      # output -> exploit-uuid-output.txt
kill <pid>
python3 app_uuid_fixed.py &  # server fixed di 127.0.0.1:8005
python3 exploit_uuid.py      # output -> exploit-uuid-fixed-output.txt
kill <pid>                   # server dimatikan setelah run; port 8005 bebas
```

### RUN 1 — API UUID VULNERABLE (output verbatim, dari `exploit-uuid-output.txt`)

```text
=== LAB 04 RONDE 3: IDOR dengan UUID yang tidak bisa ditebak ===
[*] UUID wiener (sesi): 1b38feec-3004-5774-bd54-5675fcc59817
[*] UUID acak (tidak ada): e5434b0f-41a7-4ec5-8de8-80e7cc58f166

[0] Sumber kebocoran -- GET /blog (PUBLIK, tanpa login)
    Status  : HTTP 200
    Temuan  : tautan penulis 'carlos' -> /my-account?id=4eb83d52-b8bf-5444-80fe-b523704c871f
    Artinya : UUID carlos BOCOR lewat halaman blog publik --
              penyerang tidak perlu menebak UUID sama sekali.

[1] id sendiri (?id=<UUID wiener>)
    Request : GET /my-account?id=1b38feec-3004-5774-bd54-5675fcc59817  (login sebagai wiener)
    Status  : HTTP 200
    Body    : {'id': '1b38feec-3004-5774-bd54-5675fcc59817', 'username': 'wiener', 'email': '[EMAIL-REDACTED]', 'api_key': 'AK-WIENER-DEMO-4444', 'saldo': 120000}

[a] KONTROL (a) -- wiener mengakses UUID carlos
    Request : GET /my-account?id=4eb83d52-b8bf-5444-80fe-b523704c871f  (login sebagai wiener)
    Status  : HTTP 200
    Body    : {'id': '4eb83d52-b8bf-5444-80fe-b523704c871f', 'username': 'carlos', 'email': '[EMAIL-REDACTED]', 'api_key': 'AK-CARLOS-DEMO-3333', 'saldo': 980000}

[b] KONTROL (b) -- logout, akses UUID carlos tanpa sesi
    Request : GET /my-account?id=4eb83d52-b8bf-5444-80fe-b523704c871f  (TANPA sesi (logout))
    Status  : HTTP 401
    Body    : {'error': 'login dulu'}

[c] KONTROL (c) -- wiener mengakses UUID acak (tidak ada)
    Request : GET /my-account?id=e5434b0f-41a7-4ec5-8de8-80e7cc58f166  (login sebagai wiener)
    Status  : HTTP 404
    Body    : {'error': 'user tidak ditemukan'}

=== KESIMPULAN ===
[!] BOCOR (IDOR/BOLA): wiener membaca data carlos meski ID-nya UUID:
    email=[EMAIL-REDACTED], api_key=<redacted>, saldo=980000
    UUID yang 'tidak bisa ditebak' tidak menolong -- UUID-nya
    sudah bocor lewat /blog, dan server tidak mengecek kepemilikan.
[b] Tanpa sesi: 401, tanpa data -- autentikasi ADA, yang hilang
    hanyalah pengecekan kepemilikan (otorisasi).
[c] UUID acak: 404, tanpa data -- server memeriksa keberadaan,
    bukan kepemilikan.
[1] id sendiri: normal -- 200 + data wiener.
```

### Tabel hasil percobaan — API rentan (login sebagai wiener)

| # | Percobaan | Status | Data yang terlihat |
|---|-----------|--------|--------------------|
| 0 | `GET /blog` (publik, tanpa login) | 200 | Tautan penulis `carlos` → `/my-account?id=4eb83d52-b8bf-5444-80fe-b523704c871f` — **UUID carlos bocor di sini** |
| 1 | `GET /my-account?id=<UUID wiener>` (id sendiri) | 200 | Data wiener: email `[EMAIL-REDACTED]`, API key demo, saldo 120.000 — normal |
| a | `GET /my-account?id=<UUID carlos>` (id orang lain) | 200 | **BOCOR — data carlos: email `[EMAIL-REDACTED]`, API key `AK-CARLOS-DEMO-3333`, saldo 980.000** |
| b | Sama seperti (a), tanpa sesi (logout) | 401 | Hanya `{"error": "login dulu"}` — tidak ada data bocor |
| c | `GET /my-account?id=<UUID acak, tidak ada>` | 404 | Hanya `{"error": "user tidak ditemukan"}` — tidak ada data bocor |

**Kesimpulan Run 1:** IDOR/BOLA **terkonfirmasi meski ID-nya UUID**. Enumerasi memang mustahil (2^122 kemungkinan), tapi tidak pernah dibutuhkan: UUID carlos sudah terpampang di `/blog` yang bisa dibuka siapa saja tanpa login. Kontrol (b) membuktikan autentikasi berfungsi (401 tanpa sesi) — yang hilang hanyalah otorisasi. Kontrol (c) membuktikan server memeriksa keberadaan objek, bukan kepemilikan.

### RUN 2 — API UUID FIXED (output verbatim, dari `exploit-uuid-fixed-output.txt`)

```text
=== LAB 04 RONDE 3: IDOR dengan UUID yang tidak bisa ditebak ===
[*] UUID wiener (sesi): 1b38feec-3004-5774-bd54-5675fcc59817
[*] UUID acak (tidak ada): 007bad8a-2346-4e03-94af-18ac8e01f35c

[0] Sumber kebocoran -- GET /blog (PUBLIK, tanpa login)
    Status  : HTTP 200
    Temuan  : tautan penulis 'carlos' -> /my-account?id=4eb83d52-b8bf-5444-80fe-b523704c871f

[1] id sendiri (?id=<UUID wiener>)
    Status  : HTTP 200
    Body    : {'id': '1b38feec-3004-5774-bd54-5675fcc59817', 'username': 'wiener', 'email': '[EMAIL-REDACTED]', 'api_key': 'AK-WIENER-DEMO-4444', 'saldo': 120000}

[a] KONTROL (a) -- wiener mengakses UUID carlos
    Status  : HTTP 403
    Body    : {'error': 'forbidden: bukan data milikmu'}

[b] KONTROL (b) -- logout, akses UUID carlos tanpa sesi
    Status  : HTTP 401
    Body    : {'error': 'login dulu'}

[c] KONTROL (c) -- wiener mengakses UUID acak (tidak ada)
    Status  : HTTP 403
    Body    : {'error': 'forbidden: bukan data milikmu'}

=== KESIMPULAN ===
[+] AMAN: wiener ditolak 403 saat mengakses UUID carlos.
    Perbaikan bekerja -- otorisasi berbasis sesi di server.
```

**Kesimpulan Run 2:** exploit yang sama persis kini ditolak 403, sementara akses ke data sendiri tetap normal (200). Kontrol (c) ikut menjadi 403 — bukan 404 — karena cek ownership mendahului cek keberadaan, sehingga respons tidak membocorkan apakah suatu UUID ada atau tidak. **Perbaikan terverifikasi.** Catatan: UUID carlos tetap "bocor" di `/blog` pada versi fixed — dan itu tidak lagi menjadi masalah, karena UUID yang diketahui pun tidak memberi akses tanpa kepemilikan. Inilah bukti paling bersih bahwa kerahasiaan ID memang bukan pengamanan.

---

## 3. Jurnal

### Konsep yang dikuasai

- **UUID ≠ otorisasi.** UUID hanya membuat ID sulit ditebak (anti-enumerasi); ia bukan secret, bukan credential, dan bukan pengganti cek kepemilikan. Satu referensi publik sudah cukup untuk meruntuhkannya.
- **ID bocor dari mana saja.** Halaman publik (blog/profil), respons API lain, email, JavaScript, dan header `Referer` adalah jalur bocor yang realistis — penyerang tidak pernah perlu brute-force.
- **Authentication ≠ authorization, dibuktikan dengan tiga kontrol.** (a) 200 sebagai pengguna lain = otorisasi hilang; (b) 401 tanpa sesi = autentikasi ada; (c) 404 untuk UUID acak = server memeriksa keberadaan, bukan kepemilikan. Ketiganya bersama-sama menunjuk akar masalah yang tepat.
- **Cek ownership sebelum cek keberadaan.** Selain menolak akses, urutan ini mencegah oracle keberadaan objek (403 untuk semua ID bukan milik sesi, ada atau tidak).
- **Kurangi permukaan bocor sebagai pertahanan berlapis** (slug publik, bukan UUID internal di tautan) — tapi jangan pernah jadikan itu pengganti cek ownership.

### Laporan mini ala bug bounty (11 baris)

1. Judul: IDOR/BOLA — data akun orang lain bisa dibaca lewat UUID yang bocor di halaman blog publik, /my-account?id=
2. Langkah 1: Buka /blog tanpa login — postingan "Tips Keamanan Akun" ditulis carlos, tautan penulisnya memuat UUID carlos (4eb83d52-b8bf-5444-80fe-b523704c871f).
3. Langkah 2: Login sebagai wiener, buka /my-account?id=<UUID wiener> — tampil data wiener (normal, HTTP 200).
4. Langkah 3: Ganti parameter menjadi ?id=<UUID carlos> dari /blog, kirim ulang dengan sesi wiener.
5. Langkah 4: Respons HTTP 200 berisi nama, email, dan API key carlos — padahal wiener bukan pemiliknya.
6. Bukti: GET /my-account?id=4eb83d52-b8bf-5444-80fe-b523704c871f (sesi wiener) → 200, body: {"username":"carlos","email":"carlos@...","api_key":"AK-..."}.
7. Kontrol: URL yang sama tanpa login → 401 tanpa data (autentikasi ada); UUID acak yang tidak ada → 404 (server hanya memeriksa keberadaan).
8. Akar masalah: server tidak pernah memeriksa kepemilikan — ia hanya memeriksa login dan keberadaan objek. ID yang "tidak bisa ditebak" tidak relevan karena UUID-nya sudah bocor lewat referensi publik.
9. Dampak: penyerang terotentikasi bisa membaca PII + API key akun mana pun yang UUID-nya pernah tampil di halaman publik, berujung account takeover bila API key dipakai untuk login sebagai korban.
10. Perbaikan: cek otorisasi di server pada setiap request berdasarkan ID sesi login (bukan ID dari client); tolak 403 bila ID yang diminta bukan milik sesi — idealnya endpoint tidak butuh parameter id sama sekali.
11. Catatan: pengujian berhenti di pembuktian — tidak ada data carlos yang diunduh, diubah, atau dihapus; UUID di /blog sebaiknya diganti slug publik sebagai pertahanan berlapis.

---

## 4. Kuis Space

**Pertanyaan:** Login sebagai wiener, buka `/my-account?id=wiener`, lalu ubah menjadi `?id=carlos` → tampil nama, email, dan API key Carlos. Kesimpulan + langkah lanjutan paling tepat untuk membuktikan ini IDOR/BOLA?

**Jawaban benar: opsi 1** — coba akses URL yang sama **tanpa login** dan **sebagai pengguna lain**, lalu bandingkan: bila data Carlos tetap muncul untuk wiener yang bukan pemiliknya tetapi tidak muncul tanpa login, itu membuktikan tidak ada pengecekan kepemilikan di server.

Alasan: satu observasi (data Carlos muncul untuk wiener) belum cukup untuk menyimpulkan akar masalahnya — bisa saja endpoint itu memang publik, atau memang tidak butuh login sama sekali. Dua kontrol inilah yang memisahkan hipotesisnya: (a) tanpa login → bila data tetap muncul, endpoint itu publik/tanpa autentikasi (bukan IDOR, melainkan missing authentication); bila ditolak (401), autentikasi berfungsi dan yang hilang adalah otorisasi. (b) sebagai pengguna lain (wiener) → bila data Carlos muncul, kepemilikan tidak dicek (IDOR/BOLA terkonfirmasi). Kombinasi "muncul untuk wiener, tidak muncul tanpa login" adalah sidik jari persis dari missing authorization — dan itulah yang dibuktikan lab Ronde 3 ini secara lokal: kontrol (a) = 200 + data carlos, kontrol (b) = 401 tanpa data, kontrol (c) = 404 untuk UUID acak. Opsi lain (mis. langsung menyimpulkan tanpa kontrol, atau menganggap ini sekadar "ID mudah ditebak") salah karena tidak menguji hipotesis alternatifnya.

---

## 5. Ringkasan belajar (untuk dijelaskan ulang)

> UUID membuat ID tidak bisa ditebak — tapi "tidak bisa ditebak" bukan "tidak bisa diketahui". Di lab localhost saya, UUID carlos terpampang di halaman blog publik `/blog` sebagai tautan penulis postingan, jadi penyerang tinggal menyalinnya. Sebagai wiener yang login, `GET /my-account?id=<UUID carlos>` mengembalikan HTTP 200 berisi nama, email, dan API key carlos; tanpa sesi responsnya 401 (autentikasi ada), dan UUID acak dijawab 404 (server hanya memeriksa keberadaan). Tiga kontrol itu bersama-sama membuktikan akar masalahnya adalah hilangnya pengecekan kepemilikan di server — bukan ID yang mudah ditebak. Perbaikannya: cek otorisasi berbasis sesi di server pada setiap request, sebelum memeriksa keberadaan objek (403 untuk ID bukan milik sesi), dan jangan pernah mengandalkan kerahasiaan ID — buktinya, setelah perbaikan, UUID carlos yang tetap bocor di `/blog` sudah tidak memberi akses apa pun. Bila temuan seperti ini terkonfirmasi di program nyata, laporkan dengan PoC dua akun + tiga kontrol — lalu berhenti, jangan sentuh data korban lebih jauh.
