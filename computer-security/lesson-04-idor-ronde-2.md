# Computer Security — Hari 1, Ronde 2 — Lesson 4

- **ID:** 4 — Jalur Web: Akses, Auth & Logika
- **Topik:** IDOR/BOLA lanjutan — data bocor lewat body respons redirect (302)
- **Tanggal studi:** 22 November 2026, ~10:30 WIB
- **Status:** SELESAI (Ronde 2) — dipelajari, dibuktikan dengan lab localhost, kuis dijawab
- **Aturan keras yang dipatuhi:** TIDAK ADA scan/test terhadap target apa pun. Semua lab di `127.0.0.1`, API milik sendiri, data fiktif (`example.local`, API key demo). Teknik ini hanya dipraktikkan di lab pribadi dan — di luar lab — hanya pada aset yang secara eksplisit in-scope pada program bounty yang mengizinkan.

---

## 1. Konsep ronde 2: kenapa redirect bisa membocorkan data

### 1.1 Yang dipelajari di Ronde 1 (rekap singkat)

IDOR/BOLA: server memakai ID dari request untuk mengambil objek **tanpa memeriksa kepemilikan**. Di Ronde 1 dibuktikan di `GET /api/users/<id>`: alice mengganti `1` → `2` dan membaca data bob (HTTP 200). Perbaikannya satu cek ownership di server → 403. Detail lengkap ada di `lesson-04-idor-ronde-1.md`.

### 1.2 Varian ronde 2: "sudah di-redirect, jadi aman" — salah

Pola yang sering ditemui di aplikasi nyata (dan di lab PortSwigger "User ID controlled by request parameter"):

```
GET /my-account?id=carlos   (login sebagai wiener)
→ HTTP 302, Location: /my-account?id=wiener
→ body respons: { username: carlos, email: carlos@..., api_key: AK-... }
```

Tiga hal yang membuat varian ini licin:

1. **Redirect bukan otorisasi.** Server "mengarahkan" peminta ke akunnya sendiri, tapi **tetap membangun dan mengirim body berisi data yang diminta** sebelum/sambil me-redirect. Keputusan "boleh baca atau tidak" tidak pernah diambil — server hanya mengubah tampilan.
2. **Body respons 302 itu sah menurut HTTP.** Spesifikasi mengizinkan respons redirect membawa body (biasanya pesan "klik di sini bila tidak dialihkan"). Server yang ceroboh mengisi body itu dengan data sensitif.
3. **Browser menyembunyikan kebocoran.** Browser mengikuti `Location` secara otomatis dan merender halaman tujuan — body 302 tidak pernah ditampilkan. `curl -L` pun sama: mengikuti redirect dan hanya menunjukkan respons akhir. Kebocoran hanya terlihat bila memeriksa **RAW response**: `curl` tanpa `-L`, tab Network di DevTools (klik request → Response), atau Burp Repeater/Proxy history yang menampilkan respons lengkap apa adanya.

Pelajaran intinya: **penyembunyian di UI dan redirect adalah kosmetik, bukan pengamanan.** Yang menentukan aman/tidak hanyalah apakah server memeriksa kepemilikan **sebelum** data apa pun ditulis ke respons — termasuk ke body respons redirect.

### 1.3 Apa yang TIDAK memperbaiki varian ini

- Mengganti redirect target (ke `/dashboard`, ke halaman login) — body tetap bocor.
- Menyembunyikan link/menu "My Account" orang lain di UI — penyerang memakai `curl`/skrip, bukan UI.
- Mengacak ID (UUID) — tetap bocor begitu ID diketahui dari mana saja (email, URL, respons API lain).
- Mengembalikan 302 alih-alih 200 — status-nya "terlihat aman", datanya tetap keluar.

### 1.4 Perbaikan yang benar (sama seperti Ronde 1, diterapkan lebih awal)

1. **Cek otorisasi di server berdasarkan ID sesi login, sebelum data apa pun ditulis ke respons** — termasuk body redirect. Bila `id` yang diminta ≠ pemilik sesi → tolak (403, atau 404 bila ingin menyembunyikan keberadaan objek) dengan body generik/kosong.
2. **Jangan percaya `id` dari client.** Ambil identitas dari sesi server-side; idealnya endpoint `/my-account` tidak butuh parameter `id` sama sekali — server memetakan sesi → akun sendiri.
3. **Jangan pernah menaruh data sensitif di body respons redirect.** Body 302 seharusnya kosong atau pesan generik saja.
4. Log kegagalan otorisasi (pola percobaan enumerasi ID terlihat di log).

---

## 2. Lab nyata (localhost, API milik sendiri)

Semua file di `lab-04/` (relatif terhadap folder hari ini):

- `app_redirect_vuln.py` — **baru di Ronde 2**: API yang SENGAJA rentan, endpoint `GET /my-account?id=<id>`, port `127.0.0.1:8004`
- `exploit_redirect.py` — **baru di Ronde 2**: pembuktian dengan `http.client` **tanpa mengikuti redirect**, supaya yang dibaca adalah RAW response
- `app_vulnerable.py`, `app_fixed.py`, `exploit.py` — dari Ronde 1 (tidak diubah)

**Desain lab:** 2 user fiktif — `alice` (saldo 150.000) dan `carlos` (saldo 980.000), plus `dave` sebagai id yang tidak ada. Login disimulasikan dengan header `X-User-Id: alice` (mewakili sesi login alice). Data fiktif (`example.local`, API key `AK-...-DEMO-...`) — bukan data asli siapa pun. Data carlos yang terbaca **hanya dipakai untuk membuktikan kebocoran**; tidak diunduh, diubah, atau dihapus di luar kebutuhan itu.

**Substitusi (dicatat jujur):** Lab PortSwigger "User ID controlled by request parameter" (`?id=wiener` → `?id=carlos`) membutuhkan browser dan akun PortSwigger Academy. Di sini saya mengerjakan **versi LOKAL-nya**: endpoint dan pola serangannya sama persis (parameter `id` di query string, ganti ke id orang lain, baca respons), tapi servernya API Python stdlib milik sendiri di localhost, usernya fiktif (alice/carlos), dan pembuktiannya memakai skrip `http.client` sebagai pengganti Burp Repeater — fungsinya sama untuk pembuktian ini (mengirim request dengan ID yang diubah, membaca status + header + body mentah). Tidak ada klaim memakai PortSwigger/Burp atau menguji situs PortSwigger.

**Perintah yang dijalankan** (22 Nov 2026 ~10:30 WIB):

```bash
python3 app_redirect_vuln.py &   # server di 127.0.0.1:8004
python3 exploit_redirect.py
kill <pid>                        # server dimatikan setelah run; port 8004 bebas
```

### Output run (verbatim)

```text
=== LAB 04 RONDE 2: kebocoran data di respons redirect (RAW response) ===
[*] Login sebagai alice (X-User-Id: alice)

[1] id sendiri (?id=alice)
    Request : GET /my-account?id=alice  (login sebagai alice)
    Status  : HTTP 302
    Location: /my-account?id=alice
    Body    : {'id': 'alice', 'username': 'alice', 'email': '[EMAIL-REDACTED]', 'api_key': 'AK-ALICE-DEMO-1111', 'saldo': 150000}

[2] id orang lain via URL (?id=carlos)
    Request : GET /my-account?id=carlos  (login sebagai alice)
    Status  : HTTP 302
    Location: /my-account?id=alice
    Body    : {'id': 'carlos', 'username': 'carlos', 'email': '[EMAIL-REDACTED]', 'api_key': 'AK-CARLOS-DEMO-3333', 'saldo': 980000}

[3] id yang tidak ada (?id=dave)
    Request : GET /my-account?id=dave  (login sebagai alice)
    Status  : HTTP 404
    Location: None
    Body    : {'error': 'user tidak ditemukan'}

[4] Kontrol -- ikuti redirect dari percobaan (2) seperti browser:
    Request : GET /my-account?id=alice  (login sebagai alice)
    Status  : HTTP 302
    Body    : {'id': 'alice', 'username': 'alice', 'email': '[EMAIL-REDACTED]', 'api_key': 'AK-ALICE-DEMO-1111', 'saldo': 150000}

=== KESIMPULAN ===
[!] BOCOR (IDOR/BOLA): body respons 302 untuk ?id=carlos berisi
    data carlos: email=[EMAIL-REDACTED], api_key=<redacted>, saldo=980000
    -- padahal peminta login sebagai alice dan redirect-nya
    mengarah ke akun alice. Browser yang mengikuti redirect
    hanya menampilkan data alice (lihat kontrol [4]), sehingga
    kebocoran ini TIDAK terlihat tanpa memeriksa RAW response.
[1] id sendiri: normal -- 302 + body data alice.
[3] id tidak ada: 404, tanpa redirect, tanpa data bocor.
```

### Tabel hasil percobaan (login sebagai alice)

| # | Percobaan | Status | Redirect (`Location`) | Data yang terlihat (RAW response) |
|---|-----------|--------|------------------------|-----------------------------------|
| 1 | `GET /my-account?id=alice` (id sendiri) | 302 | `/my-account?id=alice` | Data alice: email `[EMAIL-REDACTED]`, API key demo, saldo 150.000 — normal |
| 2 | `GET /my-account?id=carlos` (id orang lain via URL) | 302 | `/my-account?id=alice` | **BOCOR — data carlos: email `[EMAIL-REDACTED]`, API key `AK-CARLOS-DEMO-3333`, saldo 980.000** |
| 3 | `GET /my-account?id=dave` (id tidak ada) | 404 | — (tidak ada) | Hanya `{"error": "user tidak ditemukan"}` — tidak ada data bocor |
| 4 | Kontrol: ikuti redirect percobaan 2 seperti browser | 302 | `/my-account?id=alice` | Hanya data alice — **tampilan browser terlihat normal, kebocoran tersembunyi** |

**Kesimpulan lab:** IDOR/BOLA **terkonfirmasi dalam bentuk redirect-leak**. Status 302 dan `Location` yang mengarah ke akun sendiri memberi kesan "sudah diamankan", padahal body respons tetap berisi data lengkap pemilik id yang diminta. Tanpa memeriksa RAW response, bug ini lolos dari pengujian yang hanya melihat tampilan browser. Percobaan (3) menunjukkan server memang memeriksa keberadaan id — yang tidak diperiksa hanyalah **kepemilikan**.

---

## 3. Jurnal

### Konsep yang dikuasai

- **Redirect ≠ otorisasi.** 302 hanya mengubah halaman yang dirender; otorisasi adalah keputusan server sebelum data ditulis ke respons — termasuk ke body respons redirect.
- **Periksa RAW response, bukan tampilan browser.** Browser (dan `curl -L`) mengikuti redirect dan merender tujuan akhir; body 302 tidak pernah terlihat. Bukti kebocoran hanya ada di respons mentah: status + header `Location` + body apa adanya.
- **Body 302 boleh ada menurut HTTP** — dan justru di situlah data sensitif bisa terselip bila server ceroboh membangun respons sebelum mengecek izin.
- **Pola uji tetap "dua akun, satu request"** (Ronde 1), ditambah satu langkah: bandingkan **tampilan browser vs RAW response**. Bila keduanya berbeda (browser normal, raw bocor), itu tetap temuan valid.
- **Batasan etika saat membuktikan:** cukup satu request pembuktian dengan id orang lain; jangan lanjut mengunduh, mengubah, atau menghapus data akun lain — satu bukti kebocoran sudah cukup untuk laporan.

### Laporan mini ala bug bounty (10 baris)

1. Judul: IDOR/BOLA — data akun orang lain bocor lewat body respons 302 di /my-account?id=
2. Langkah 1: Login sebagai wiener (akun sendiri).
3. Langkah 2: Buka /my-account?id=wiener — tampil data wiener (normal).
4. Langkah 3: Ubah parameter menjadi ?id=carlos, kirim ulang dengan sesi wiener.
5. Langkah 4: Periksa RAW response (bukan tampilan browser): status 302, Location ke akun wiener, tapi body berisi email + API key carlos.
6. Bukti: GET /my-account?id=carlos (sesi wiener) → 302, Location: /my-account?id=wiener, body: {"username":"carlos","email":"carlos@...","api_key":"AK-..."}.
7. Dampak: penyerang terotentikasi bisa membaca PII + API key akun mana pun (enumerasi id), berujung account takeover bila API key dipakai untuk login sebagai korban.
8. Perbaikan: cek otorisasi di server pada setiap request berdasarkan id sesi login (bukan id dari client); tolak 403 bila id yang diminta bukan milik sesi.
9. Perbaikan (lanjut): jangan kirim data sensitif apa pun di body respons redirect; redirect dan penyembunyian UI bukan pengamanan.
10. Catatan: pengujian berhenti di pembuktian — tidak ada data carlos yang diunduh, diubah, atau dihapus.

---

## 4. Kuis Space

**Pertanyaan:** Login sebagai wiener, buka `/my-account?id=wiener`, lalu ubah menjadi `?id=carlos` → tampil email + API key carlos. Tindakan + kesimpulan paling tepat?

**Jawaban benar: opsi 0** — ini IDOR/BOLA **terkonfirmasi**; laporkan dengan PoC dua akun + rekomendasi cek otorisasi di server; **jangan lanjut mengunduh/mengubah data carlos**.

Alasan: dua syarat pembuktian terpenuhi — (a) request sebagai wiener ke objek wiener menampilkan data wiener, (b) request yang sama dengan sesi wiener ke objek carlos menampilkan data carlos (email + API key, data privat yang semestinya tidak terlihat). Itu definisi IDOR/BOLA (CWE-639, OWASP A01), bukan false positive dan bukan "sekadar bisa menebak URL". Tindakan benar berikutnya adalah menulis laporan dengan PoC dua akun itu + rekomendasi perbaikan (cek ownership server-side berdasarkan sesi login), lalu berhenti — melanjutkan mengunduh/mengubah data korban melanggar scope dan etika bounty, dan tidak menambah nilai bukti apa pun. Lab Ronde 2 di atas membuktikan pola yang sama persis secara lokal: `?id=carlos` sebagai alice mengembalikan data carlos di body respons 302.

---

## 5. Ringkasan belajar (untuk dijelaskan ulang)

> IDOR tidak selalu tampil sebagai HTTP 200 yang terang-terangan. Dalam varian redirect-leak, server menjawab 302 dan mengarahkan peminta ke akunnya sendiri — terlihat aman di browser — tapi body responsnya tetap berisi data lengkap pemilik id yang diminta. Browser menyembunyikan body itu karena langsung mengikuti `Location`; hanya RAW response yang menunjukkan kebocorannya. Saya membuktikannya di lab localhost: sebagai alice, `?id=carlos` mengembalikan 302 ke akun alice namun body-nya berisi email, API key, dan saldo carlos, sementara id yang tidak ada dijawab 404 tanpa data. Perbaikannya tetap sama seperti Ronde 1: cek kepemilikan di server berdasarkan sesi login sebelum data apa pun ditulis ke respons, jangan percaya id dari client, dan jangan pernah mengandalkan redirect atau penyembunyian UI sebagai pengamanan. Dan bila temuan seperti ini terkonfirmasi di program nyata, laporkan dengan PoC dua akun — lalu berhenti, jangan sentuh data korban lebih jauh.
