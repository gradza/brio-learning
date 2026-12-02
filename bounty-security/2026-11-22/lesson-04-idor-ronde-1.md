# Bounty-Security — Hari 1, Ronde 1 — Lesson 4

- **ID:** 4 — Jalur Web: Akses, Auth & Logika
- **Topik:** Broken access control & IDOR/BOLA: mengganti ID, membuka data orang lain
- **Tanggal studi:** 22 November 2026, ~10:16 WIB (03:16 UTC)
- **Status:** SELESAI (Ronde 1) — dipelajari, dibuktikan dengan lab localhost, kuis dijawab
- **Aturan keras yang dipatuhi:** TIDAK ADA scan/test terhadap target apa pun. Semua lab di `127.0.0.1`, API milik sendiri, data fiktif (`example.local`, API key demo). Teknik ini hanya dipraktikkan di lab pribadi dan — di luar lab — hanya pada aset yang secara eksplisit in-scope pada program bounty yang mengizinkan.

---

## 1. Riset dari sumber nyata

### Sumber yang dibaca (22 Nov 2026)

| # | Sumber | URL |
|---|--------|-----|
| 1 | PortSwigger — "Testing for IDORs" (Burp Suite docs, di-update 20 Nov 2026) | https://portswigger.net/burp/documentation/desktop/testing-workflow/vulnerabilities/access-controls/testing-for-idors |
| 2 | PortSwigger Web Security Academy — lab Access Control (Referer-based; seri lab yang sama memuat lab IDOR "User ID controlled by request parameter" dan "Insecure Direct Object References") | https://portswigger.net/web-security/access-control/lab-referer-based-access-control |
| 3 | OWASP Developer Guide — OWASP Top 10 (A01:2025 Broken Access Control) | https://devguide.owasp.org/en/02-foundations/05-top-ten/ |
| 4 | OWASP Top 10:2025 — daftar resmi | https://owasp.org/Top10/2025/ |
| 5 | Penjelasan pendukung (angka prevalensi & pemetaan CWE) | https://www.coppersun.dev/blog/idor-access-control-by-the-numbers/ |

### 1.1 Apa itu Broken Access Control?

Aplikasi **memverifikasi siapa user itu (authentication) tapi tidak memeriksa apa yang boleh dilakukan user itu (authorization)**. Akibatnya user yang sudah login bisa membaca, mengubah, atau menghapus data/fungsi di luar izinnya.

- **OWASP Top 10:2021 — A01 Broken Access Control, peringkat #1** (naik dari #5 pada 2017). Hadir pada 94% aplikasi yang diuji OWASP, dengan 318.487 kemunculan CWE terkait — terbanyak dari semua kategori.
- **OWASP Top 10:2025 — A01 tetap #1.** OWASP melaporkan 100% aplikasi yang diuji menunjukkan suatu bentuk broken access control; edisi 2025 juga memasukkan SSRF ke dalam A01.
- CWE yang dipetakan ke A01 antara lain CWE-284 (improper access control), CWE-862 (missing authorization), CWE-863 (incorrect authorization), dan **CWE-639 (authorization bypass through a user-controlled key — inilah IDOR)**.

### 1.2 IDOR / BOLA — definisi

**IDOR (Insecure Direct Object Reference):** aplikasi memakai input yang dikontrol user (mis. `id` di URL, query string, body JSON, atau nama file) untuk mengakses objek — file, direktori, atau baris database — **secara langsung, tanpa memeriksa apakah user itu berhak atas objek tersebut**. Mengganti ID-nya saja sudah cukup untuk membuka data orang lain.

**BOLA (Broken Object Level Authorization)** adalah nama yang sama untuk kegagalan ini pada API — **API1:2023 di OWASP API Security Top 10** (peringkat #1 juga). IDOR = istilah umum (web + API); BOLA = istilah API-nya. Mekanisme dan perbaikannya identik.

Contoh kanonis dari PortSwigger Academy: login sebagai `wiener`, buka My Account, URL-nya `GET /my-account?id=wiener`. Ganti `id=wiener` menjadi `id=carlos` → server mengembalikan halaman akun carlos beserta API key-nya, HTTP 200. Itulah IDOR: **satu parameter diganti, data orang lain muncul**. Lab IDOR PortSwigger yang lain: transcript chat disimpan sebagai file statis (`2.txt` milik sendiri → coba `1.txt` → transcript user lain, berisi password).

### 1.3 Privilege escalation: vertikal vs horizontal

| Jenis | Arti | Contoh |
|---|---|---|
| **Horizontal** | Mengakses data/fungsi user lain **pada level privilege yang sama** | User biasa membaca profil, order, invoice, atau pesan user biasa lain (IDOR/BOLA klasik) |
| **Vertikal** | Mengakses fungsi/data **di atas level privilege sendiri** | User biasa memanggil endpoint admin (`/admin`, `POST /api/admin/users`), atau mengubah `role`/`is_admin` di cookie/request menjadi admin |
| **Context-dependent** (bentuk ketiga, menurut PortSwigger) | Aksi yang benar di waktu/urutan yang salah | Melewati satu langkah dalam proses multi-step yang tidak punya cek akses |

IDOR hampir selalu **horizontal**, tapi bisa menjadi vertikal bila ID yang diganti mengarah ke objek milik admin (mis. API key administrator).

### 1.4 Kenapa bug ini ada di mana-mana?

1. Developer memeriksa **keberadaan** objek ("apakah id ini ada?"), bukan **kepemilikan** ("apakah id ini milik peminta?").
2. Cek otorisasi hanya dipasang di **halaman/UI**, bukan di **API** yang menyajikan datanya. Menyembunyikan tombol di UI tidak berarti apa-apa — penyerang memakai `curl`.
3. ID sekuensial (1, 2, 3…) membuat enumerasi mudah, tapi **UUID pun TIDAK memperbaiki bug ini** — UUID bocor lewat URL, email, dan respons API lain. Yang memperbaiki hanyalah **cek kepemilikan di server**. UUID hanya membuat tebakan lebih sulit.
4. Pola "percaya pada input klien" (role di cookie, `userId` di body JSON, hidden form field) — server harus selalu mengambil identitas dari **sesi server-side**, bukan dari apa yang dikirim klien.

### 1.5 Cara menemukan (metodologi, sesuai PortSwigger)

Inti metodenya: **dua akun, satu request.**

1. Buat/miliki dua akun (A dan B) — di program bounty, umumnya diperbolehkan membuat akun sendiri.
2. Login sebagai A, tangkap satu request yang mengembalikan data A. Perhatikan di mana letak referensi objeknya (path, query, body, nama file).
3. Replay request yang sama dengan sesi A, tapi ganti referensinya ke objek milik B.
4. Kalau respons mengembalikan data B (HTTP 200 + isi data B) → **IDOR terkonfirmasi**. Bandingkan dengan respons normal A untuk memastikan itu benar data B, bukan error generik.
5. Di Burp: kirim ke Intruder (Sniper), fuzz ID-nya dengan daftar nilai, cari respons 200 yang isinya data orang lain.

### 1.6 Perbaikan (yang benar)

- **Cek kepemilikan di server pada SETIAP request** — deny by default. Pola paling kuat: jadikan kepemilikan bagian dari query-nya (`WHERE id = ? AND owner_id = ?`), sehingga tidak ada jalur kode yang bisa lupa mengecek.
- Jangan biarkan klien menamai resource bila tidak perlu: petakan sesi → resource di server-side.
- Kalau ID harus diekspos, tetap cek ownership — UUID bukan pengganti cek.
- Log dan alert atas kegagalan otorisasi (pola percobaan enumerasi ID terlihat di log).
- Catatan dari beberapa referensi: mengembalikan 404 alih-alih 403 pada objek yang bukan milik peminta bisa mencegah konfirmasi keberadaan objek — tapi ini detail lanjutan; yang wajib adalah **menolak aksesnya**.

---

## 2. Lab nyata (localhost, API milik sendiri)

Semua file di `lab-04/` (relatif terhadap folder hari ini):

- `app_vulnerable.py` — API Python stdlib (`http.server`) yang **sengaja** tanpa cek otorisasi
- `app_fixed.py` — API yang sama + cek otorisasi (ownership)
- `exploit.py` — skrip pembuktian (urllib stdlib)
- `README.md` — cara menjalankan ulang

**Desain lab:** 2 user fiktif — `alice` (id=1, saldo 150.000) dan `bob` (id=2, saldo 2.750.000). Login disimulasikan dengan header `X-User-Id` (mewakili sesi). Endpoint: `GET /api/users/<id>`. Data fiktif (`example.local`, API key `AK-...-DEMO-...`) — bukan data asli siapa pun.

**Substitusi tool (dicatat jujur):** PortSwigger memakai Burp Suite (Intruder/Repeater) untuk pengujian ini. Di lab ini saya memakai **skrip Python `urllib` stdlib** sebagai pengganti Burp — fungsinya sama untuk pembuktian ini (mengirim request dengan ID yang diubah, membaca status + body). Tidak ada klaim memakai Burp.

**Perintah yang dijalankan** (server di `127.0.0.1:8001`, dieksekusi 22 Nov 2026 ~10:16 WIB):

```bash
python3 app_vulnerable.py &   # RUN 1
python3 exploit.py
kill <pid>
python3 app_fixed.py &        # RUN 2
python3 exploit.py
kill <pid>
```

### RUN 1 — API VULNERABLE (output asli, verbatim)

```text
=== RUN 1: API VULNERABLE ===
[*] Login sebagai alice (id=1)
[1] GET /api/users/1 sebagai alice -> HTTP 200 : {'id': 1, 'username': 'alice', 'email': '[EMAIL-REDACTED]', 'api_key': 'AK-ALICE-DEMO-1111', 'saldo': 150000}
[2] GET /api/users/2 sebagai alice -> HTTP 200 : {'id': 2, 'username': 'bob', 'email': '[EMAIL-REDACTED]', 'api_key': 'AK-BOB-DEMO-2222', 'saldo': 2750000}
[!] VULNERABLE: alice bisa membaca data bob (IDOR/BOLA TERBUKTI).
    Data bob yang bocor: username=bob, email=[EMAIL-REDACTED], api_key=<redacted>, saldo=2750000
```

**Kesimpulan Run 1:** hanya dengan mengganti `1` → `2` di URL, alice (user biasa) membaca seluruh data bob termasuk API key dan saldo. Ini persis pola PortSwigger `?id=wiener` → `?id=carlos`. IDOR/BOLA **terbukti**.

### Perbaikan yang diterapkan (`app_fixed.py`)

Satu cek, di server, sebelum data dikembalikan:

```python
caller = int(self.headers.get("X-User-Id", ""))  # identitas dari sesi
if caller != uid:
    return self._send(403, {"error": "forbidden: bukan data milikmu"})
```

Tidak ada perubahan lain: data, endpoint, dan format respons sama. Satu `if` inilah beda antara bocor dan aman.

### RUN 2 — API FIXED (output asli, verbatim)

```text
=== RUN 2: API FIXED ===
[*] Login sebagai alice (id=1)
[1] GET /api/users/1 sebagai alice -> HTTP 200 : {'id': 1, 'username': 'alice', 'email': '[EMAIL-REDACTED]', 'api_key': 'AK-ALICE-DEMO-1111', 'saldo': 150000}
[2] GET /api/users/2 sebagai alice -> HTTP 403 : {'error': 'forbidden: bukan data milikmu'}
[+] AMAN: server menolak (403) - alice TIDAK bisa membaca data bob.
```

**Kesimpulan Run 2:** exploit yang sama persis kini ditolak 403. Data sendiri tetap bisa dibaca (200) — perbaikan tidak merusak fungsi normal. **Perbaikan terverifikasi.**

### Catatan eksekusi

Run pertama sempat gagal karena kesalahan shell saya sendiri (path relatif `exploit.py` tidak ketemu — server jalan di subshell yang berbeda direktori, dan satu proses server yatim sempat tertinggal). Saya menghentikan proses lama, memastikan port 8001 bebas (`port 8001 free`), lalu menjalankan ulang dengan path absolut. Kedua run di atas adalah hasil dari eksekusi ulang yang bersih.

---

## 3. Jurnal

### Konsep yang dikuasai

- **Authentication ≠ authorization.** Login berhasil hanya menjawab "siapa kamu". IDOR terjadi ketika server berhenti di situ dan tidak pernah bertanya "bolehkah kamu menyentuh objek ini".
- **IDOR = BOLA.** Satu bug, dua nama: IDOR (umum/web), BOLA (API, OWASP API1:2023). Keduanya CWE-639 di bawah A01 Broken Access Control.
- **Horizontal vs vertikal.** IDOR klasik itu horizontal (sesama user biasa). Vertikal adalah naik peran (user → admin). Keduanya berakar pada cek otorisasi yang hilang; IDOR bisa berubah vertikal bila objek yang diakses milik admin.
- **ID yang tidak bisa ditebak ≠ aman.** UUID/mengacak ID hanya menyulitkan enumerasi. Tanpa cek ownership, satu kebocoran ID di mana saja (email, URL, respons API lain) sudah cukup.
- **Cek harus di server, di API, di setiap request.** Cek di UI saja tidak ada gunanya; penyerang tidak memakai UI.

### Prasyarat untuk menguji (di dunia nyata, in-scope saja)

1. Dua akun milik sendiri (A dan B) pada aset yang in-scope.
2. Satu request yang mengembalikan data milik A, dengan referensi objek yang terlihat (ID di path/query/body/nama file).
3. Kemampuan replay request dengan sesi A dan ID milik B (Burp Repeater / `curl` / skrip).
4. Pembanding: respons normal A vs respons hasil penggantian ID — pastikan yang kembali benar data B, bukan halaman error atau data generik.

### Dampak realistis

- **Baca data orang lain:** profil, email, alamat, invoice/order, pesan pribadi, dokumen, API key (seperti lab PortSwigger: API key carlos bocor → login sebagai carlos).
- **Eskalasi:** dari baca → ubah (ganti email korban → reset password → **account takeover**). Ini rantai klasik IDOR → ATO.
- **Skala:** karena ID sering sekuensial, satu celah bisa dieksploitasi massal dengan enumerasi otomatis (semua order, semua invoice, semua user).
- **Kenapa severity tinggi:** OWASP menaruhnya #1 bukan karena tekniknya canggih — justru karena **sangat umum, sangat mudah dieksploitasi, dan dampaknya langsung ke data pengguna**. Di bug bounty, IDOR pada data sensitif umumnya dinilai High–Critical (tergantung sensitivitas data dan apakah lintas tenant / berujung privilege escalation).

### Bagaimana triager memvalidasi temuan

Seorang triager (atau hunter yang menulis laporan) harus membuktikan bahwa ini **bukan sekadar "bisa menebak URL"**:

1. **Dua akun, bukti berdampingan:** request sebagai A ke objek A (200, data A) vs request sebagai A ke objek B (200, data B). Sertakan kedua request/response lengkap (header sesi disamarkan bila perlu — jangan pernah menulis secret ke laporan).
2. **Pastikan bukan data publik:** objek B harus data yang semestinya privat (bukan profil publik).
3. **Tunjukkan dampaknya:** data sensitif apa yang terlihat (PII, token, finansial) dan apa yang bisa dilakukan selanjutnya (baca saja? ubah? hapus?).
4. **Uji batasnya:** apakah hanya baca, atau juga tulis (PUT/DELETE dengan ID orang lain)? Apakah enumerasi sekuensial berhasil? Apakah UUID/ID acak tetap bisa diakses bila diketahui?
5. **Singkirkan false positive:** pastikan respons "data B" bukan cache, bukan halaman error yang kebetulan mirip, dan bukan data milik A yang tertukar tampilannya.
6. **Sebutkan perbaikan yang disarankan:** cek ownership server-side di setiap request (ideal: jadikan bagian dari query), deny by default, log kegagalan otorisasi.

---

## 4. Kuis Space

**Pertanyaan:** "Di mana satu-satunya tempat yang sah untuk mempraktikkan teknik ini di luar lab pribadi?"

| Opsi | Isi |
|------|-----|
| 0 | Situs publik mana pun |
| 1 | **Aset yang secara eksplisit in-scope pada program bounty yang mengizinkan** |
| 2 | Situs perusahaan besar |
| 3 | Di mana pun selama pakai VPN |

**Jawaban benar: opsi 1.**

Alasan: teknik IDOR mengakses data milik orang lain — di luar lab pribadi, itu hanya sah bila ada **izin tertulis yang jelas**: aset tercantum in-scope dalam program bounty (atau perjanjian pentest) yang mengizinkan pengujian tersebut. "Situs publik" (0) dan "perusahaan besar" (2) bukan izin — publik ≠ boleh diuji. VPN (3) hanya menyembunyikan asal, bukan memberi izin; menguji tanpa izin tetap pelanggaran hukum/ketentuan, VPN atau tidak. Aturan Space: **hanya uji di dalam scope program bounty yang mengizinkan, tidak pernah di luar itu.**

---

## 5. Ringkasan belajar (untuk dijelaskan ulang)

> Broken access control (OWASP A01, #1 sejak 2021 dan tetap #1 pada 2025) adalah kegagalan memeriksa *authorization* setelah *authentication*. IDOR/BOLA — nama API-nya BOLA, OWASP API1:2023 — adalah bentuk paling terkenalnya: server memakai ID dari request untuk mengambil objek tanpa memeriksa kepemilikan. Mengganti `id=1` menjadi `id=2` sudah cukup untuk membaca data orang lain. Itu eskalasi horizontal; bila objeknya milik admin atau fungsinya fungsi admin, jadinya vertikal. UUID tidak memperbaiki apa-apa — yang memperbaiki hanyalah cek kepemilikan di server pada setiap request. Saya membuktikannya di lab localhost: API tanpa cek mengembalikan data bob ke alice (HTTP 200), dan setelah satu `if` ownership ditambahkan, request yang sama ditolak (HTTP 403) sementara akses ke data sendiri tetap normal (200). Cara mengujinya di dunia nyata: dua akun milik sendiri, satu request, ganti ID-nya — dan hanya pada aset in-scope yang mengizinkan.
