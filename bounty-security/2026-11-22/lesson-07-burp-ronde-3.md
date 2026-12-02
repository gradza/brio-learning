# Lesson 07 — Burp Suite: Repeater untuk Blind SQLi Conditional Responses ("Welcome back")

- **Space:** Bounty-Security · **Jalur:** Tools & Otomasi · **ID topik:** 7
- **Tanggal studi:** 2026-11-22 (Ronde 3 dari 3 — **Mahir**)
- **Status:** Ronde 3 SELESAI — workflow Proxy → History → Repeater dibuktikan pada blind SQL injection dengan conditional responses, manual tanpa Intruder, dan 3 karakter pertama password administrator terekstrak (`s3c`).
- **Ronde 1:** `lesson-07-burp-ronde-1.md` — Proxy + History + Repeater + Intruder (Sniper) di Toko Lab (`/search`, `/product`).
- **Ronde 2:** `lesson-07-burp-ronde-2.md` — workflow History → Repeater untuk IDOR (`/my-account?id=`).

> ⚠️ **SUBSTITUSI JUJUR — BACA DULU:** Burp Suite **TIDAK tersedia di VM ini** (aplikasi GUI, tidak terinstal), dan lab PortSwigger "Blind SQL injection with conditional responses" butuh browser + Burp asli — jadi lesson ini mengerjakan **versi LOKAL-nya** dengan tool pengganti yang saya tulis sendiri (Python stdlib, di `lab-07/` dan `lab-03/`). **Saya tidak memakai Burp Suite sama sekali.** Semua output di file ini adalah **output asli hasil run**, bukan karangan. Data di lab ini PALSU (`administrator:s3cure-admin-99`, `[EMAIL-REDACTED]`) dan hanya ada di aplikasi lokal milik sendiri.

---

## 1. Fokus ronde 3 (apa yang berbeda dari ronde 1–2)

Ronde 1 membuktikan **refleksi** dan **enumerasi**; ronde 2 membuktikan **IDOR** — keduanya memakai perbedaan respons yang *kelihatan* (data tampil, status berubah). Ronde 3 memakai workflow yang sama untuk kasus yang responsnya **tidak menampilkan apa-apa**: blind SQL injection dengan conditional responses, pola PortSwigger — cookie `TrackingId` ditempel ke query, dan satu-satunya sinyal adalah ada/tidaknya teks **"Welcome back"**. Status selalu 200, tidak ada data query yang tampil, tidak ada error DB yang bocor (error ditelan). Satu bit informasi per request — dan Repeater manual sudah cukup untuk mengekstraknya, tanpa Intruder.

Alur yang dipraktikkan (persis alur Burp asli):

```
1. BROWSING NORMAL lewat proxy  -> request terekam di History (filter host lab)
2. BACA HISTORY                 -> temukan GET /blind-bool + cookie TrackingId
3. SEND TO REPEATER             -> request itu dikirim ulang apa adanya (baseline)
4. REPEATER: ubah SATU hal      -> nilai cookie TrackingId, satu kondisi per kiriman
5. BANDINGKAN                   -> status + panjang + ADA/TIDAKNYA "Welcome back"
```

---

## 2. Lab yang dibangun / diubah (lokal saja)

### 2.1 Endpoint `/blind-bool` sudah ada — dari Lesson 3 Ronde 3 (dipakai apa adanya, lalu diperluas)

`lab-03/app_r3.py` (port `127.0.0.1:8767`) **sudah dibuat oleh Lesson 3 Ronde 3** sebelum ronde ini dimulai: `GET /blind-bool?q=...` dengan oracle "Welcome back" (baris query ada → muncul, tidak ada → hilang), plus `/blind-bool-aman` berparameter. Bukti ronde itu sudah lulus sebelum saya menyentuh file ini (`lab-03/exploit-r3-output.txt`: password lengkap `s3cure-admin-99`, 283 request). Yang belum ada: **mode cookie `TrackingId`** seperti lab PortSwigger yang asli — ronde 3 Lesson 3 memakai parameter `q`, bukan cookie.

Karena itu saya **menambah (bukan mengganti)** pada `app_r3.py`, dengan komentar `Lesson 7 Ronde 3` di setiap tambahan:

| Perubahan | Isi |
|---|---|
| Tabel `tracking` (baru, di `init_db`) | `tracking(tracking_id, username)`, seed `('abc123', 'wiener')` — nilai `TrackingId` yang dikenali aplikasi, seperti di lab PortSwigger. |
| Mode cookie di `/blind-bool` | Bila request membawa cookie `TrackingId`, oracle memakai cookie itu: `SELECT username FROM tracking WHERE tracking_id = '<TrackingId>'` (konkatenasi string — sengaja rentan). Bila **tidak ada** cookie, perilaku mode-`q` Lesson 3 **tidak berubah**. |
| Mode cookie di `/blind-bool-aman` | Sama, tapi berparameter (`tracking_id = ?`) — payload menjadi data biasa. |
| `POST /api/profile` + `GET /api/admin` (baru) | Lab mini untuk **kuis** ronde ini (lihat §7): `role` yang dikirim mengubah *tampilan* profil, tapi **tidak pernah** mengubah role server-side (`SESSION_ROLES`); `GET /api/admin` memeriksa role server-side → selalu 403 untuk sesi lab. |
| `_cookies()` + `SESSION_ROLES` | Helper parse header `Cookie`; penyimpanan role server-side (hanya dibaca, tidak pernah ditulis oleh `/api/profile`). |

**Regresi terverifikasi:** setelah semua edit, `lab-03/exploit_r3.py` dijalankan ulang penuh — exit code **0**, password lengkap `s3cure-admin-99` terekstrak lagi (283 request, 0,16 dtk). Output: `lab-03/exploit-r3-regression-r7.txt`. Mode-`q` Lesson 3 tidak rusak.

### 2.2 `proxy.py` diperluas — tetap localhost-only

`lab-07/proxy.py` semula hanya meneruskan ke `127.0.0.1:18007`. Supaya workflow Proxy → History bisa menjelajahi `/blind-bool` lab-03 lewat proxy yang sama, allowlist ditambah `127.0.0.1:8767` (dan `localhost:8767`). **Host lain tetap 403.** Keduanya aplikasi lab milik sendiri di localhost; tidak ada pelebaran ke target luar.

### 2.3 Driver baru di `lab-07/`

| File | Isi |
|---|---|
| `repeater_blind.py` | **Pengganti Burp Repeater** untuk ronde ini: baseline + 8 variasi payload kondisional manual di cookie `TrackingId` (target `127.0.0.1:8767/blind-bool`), plus pembanding `/blind-bool-aman`. Tanpa Intruder, tanpa sqlmap. |
| `repeater-blind-output.txt` | Output lengkap `repeater_blind.py` (exit 0). |
| `quiz_verify.py` | Verifikasi kuis: prosedur opsi 1 terhadap `POST /api/profile` + `GET /api/admin` (target `127.0.0.1:8767`). |
| `quiz-verify-output.txt` | Output lengkap `quiz_verify.py` (exit 0). |
| `history.jsonl` | + entri **#6–#10** (tangkapan proxy ronde 3; entri #1–#5 ronde 1–2 tidak diubah). |
| `proxy-ronde3.log` | Log proxy ronde 3. |
| `lab-03/app-r3-r7.log` | Log server `app_r3.py` selama ronde 3. |

**Batas keamanan (tidak berubah):** `proxy.py` hanya meneruskan ke `127.0.0.1:18007` dan `127.0.0.1:8767`; `repeater_blind.py` / `quiz_verify.py` hanya mengirim ke `127.0.0.1:8767`. **Tidak ada request apa pun ke target luar.** Cookie `TrackingId=abc123` dan `session=wiener` hanya nilai lab lokal — bukan akun, kredensial, atau sesi nyata.

Cara menjalankan ulang:

```bash
cd ~/workspace/brio-belajar/bounty-security/2026-11-22/lab-03
python3 app_r3.py            # terminal 1 — app lab (termasuk /blind-bool) di 127.0.0.1:8767
cd ../lab-07
python3 -u proxy.py          # terminal 2 — proxy pengganti di 127.0.0.1:18080
# terminal 3 — browsing normal lewat proxy (kosongkan NO_PROXY agar curl tidak bypass):
export NO_PROXY= no_proxy=
curl -x http://127.0.0.1:18080 -H "Cookie: TrackingId=abc123" \
  "http://127.0.0.1:8767/blind-bool"
# kirim ke Repeater (9 percobaan manual) + verifikasi kuis:
python3 repeater_blind.py --tee repeater-blind-output.txt
python3 quiz_verify.py --tee quiz-verify-output.txt
```

---

## 3. Langkah 1 — Browsing normal lewat proxy, baca History (filter host lab)

Perintah (22 Nov 2026 ~10:56 WIB; `NO_PROXY` dikosongkan seperti ronde 1–2):

```bash
curl -x http://127.0.0.1:18080 -H "Cookie: TrackingId=abc123" \
  "http://127.0.0.1:8767/blind-bool"
```

Sebelumnya, halaman muka dijelajahi dulu lewat proxy (`GET /` → 200, 547 byte) seperti pengguna biasa — bukan langsung menyerang endpoint. Filter host lab (`grep 8767 history.jsonl`) menunjukkan semua tangkapan lab-03:

```json
{"#": 6, "time": "2026-11-22T03:56:16", "method": "GET", "url": "http://127.0.0.1:8767/", "status": 200, "length": 547, "mime": "text/html; charset=utf-8", "ms": 1.4}
{"#": 7, "time": "2026-11-22T03:56:16", "method": "GET", "url": "http://127.0.0.1:8767/blind-bool", "status": 200, "length": 494, "mime": "text/html; charset=utf-8", "ms": 1.5}
{"#": 8, "time": "2026-11-22T04:04:28", "method": "GET", "url": "http://127.0.0.1:8767/blind-bool", "status": 200, "length": 488, "mime": "text/html; charset=utf-8", "ms": 8.6}
{"#": 9, "time": "2026-11-22T04:04:28", "method": "POST", "url": "http://127.0.0.1:8767/api/profile", "status": 200, "length": 622, "mime": "text/html; charset=utf-8", "ms": 0.9}
{"#": 10, "time": "2026-11-22T04:04:43", "method": "GET", "url": "http://127.0.0.1:8767/blind-bool", "status": 200, "length": 488, "mime": "text/html; charset=utf-8", "ms": 1.0}
```

Yang penting dari langkah ini: dari History terlihat request `GET /blind-bool` **membawa cookie `TrackingId`** dan responsnya 200 — kandidat untuk dikirim ke Repeater. Tanpa History, hunter tidak tahu cookie mana yang dipakai aplikasi sebagai input query.

**Catatan jujur tentang entri #7 (494 byte) vs #8/#10 (488 byte):** entri #7 direkam **sebelum** perbaikan bug di §5 ditemukan — saat itu mode cookie masih mengembalikan "Pencarian selesai." untuk semua nilai (494 byte = halaman tanpa "Welcome back"). Setelah perbaikan, request yang sama mengembalikan "Welcome back" (488 byte). Panjang yang berbeda di sini justru **bukti** bahwa respons berubah karena perbaikan server, bukan karena payload. Entri #7 saya biarkan apa adanya di History (History tidak diedit mundur — seperti di Burp, rekaman adalah rekaman), dan yang dipakai sebagai baseline Repeater adalah respons **pasca-perbaikan** (482 karakter = 488 byte, lihat §4.1 tentang satuan panjang).

---

## 4. Langkah 2 — Kirim ke Repeater, uji manual 9 variasi payload kondisional

```bash
python3 repeater_blind.py --tee repeater-blind-output.txt   # exit code 0
```

### 4.1 Catatan satuan panjang (byte vs karakter)

`repeater_blind.py` mengukur `len()` pada body yang sudah di-decode → **karakter**. Proxy/History mengukur `len()` pada body mentah → **byte**. Halaman ini mengandung 3 karakter "—" (em dash, 3 byte UTF-8 per karakter), jadi halaman "Welcome back" = **482 karakter = 488 byte**, dan halaman tanpa "Welcome back" = **488 karakter = 494 byte** — selisih yang sama (6) di kedua cara hitung. Keduanya benar; yang penting konsisten memakai satu cara hitung saat membandingkan. (Jebakan yang sama sudah dicatat ronde 2: `/search?q=jaket` 265 byte vs 261 karakter.) Di tabel §4.2 saya tulis keduanya.

### 4.2 Tabel perbandingan — 9 percobaan (baseline + 2 kontrol + 6 tebakan)

| Percobaan | Cookie `TrackingId` (disingkat) | Status | Panjang | "Welcome back" |
|---|---|---|---|---|
| Baseline | `abc123` | 200 | 482 kar. (488 byte) | **MUNCUL** |
| #1 kontrol BENAR | `abc123' AND '1'='1'-- ` | 200 | 482 kar. (488 byte) | **MUNCUL** |
| #2 kontrol SALAH | `abc123' AND '1'='2'-- ` | 200 | 488 kar. (494 byte) | HILANG |
| #3 pos1 = `'s'` ? | `...' AND (SELECT substr(password,1,1) FROM users WHERE username='administrator')='s'-- ` | 200 | 482 kar. (488 byte) | **MUNCUL** |
| #4 pos1 = `'a'` ? | `...substr(password,1,1)...='a'-- ` | 200 | 488 kar. (494 byte) | HILANG |
| #5 pos2 = `'3'` ? | `...substr(password,2,1)...='3'-- ` | 200 | 482 kar. (488 byte) | **MUNCUL** |
| #6 pos2 = `'a'` ? | `...substr(password,2,1)...='a'-- ` | 200 | 488 kar. (494 byte) | HILANG |
| #7 pos3 = `'c'` ? | `...substr(password,3,1)...='c'-- ` | 200 | 482 kar. (488 byte) | **MUNCUL** |
| #8 pos3 = `'a'` ? | `...substr(password,3,1)...='a'-- ` | 200 | 488 kar. (494 byte) | HILANG |

**Hasil: 3 karakter pertama password administrator = `s3c`** — cocok dengan `s3cure-admin-99` yang terbukti lewat UNION di Lesson 3 Ronde 1 dan lewat blind boolean mode-`q` di Lesson 3 Ronde 3 (283 request, password lengkap). Ekstraksi berhenti di 3 karakter sesuai tugas (sisanya hanya pengulangan pola yang sama; Lesson 3 Ronde 3 sudah membuktikan 15/15 karakter).

**Pembanding aman** (di dalam output yang sama): payload kontrol BENAR #1 ke `/blind-bool-aman` → 200, 488 karakter, "Welcome back" **HILANG**. Parameterized query membuat payload kondisional menjadi string biasa — tidak ada oracle, tidak ada ekstraksi.

### 4.3 Mengapa tiap percobaan ada (bukan sekadar mengulang)

- **Baseline** — membuktikan nilai asli `abc123` dikenali aplikasi ("Welcome back" muncul tanpa injeksi apa pun). Tanpa ini, tidak ada titik acuan: "hilang" bisa berarti apa saja.
- **#1 `1=1` (kontrol BENAR)** — membuktikan oracle-nya hidup: kondisi yang *pasti* benar menghasilkan "Welcome back". Bila ini hilang, oracle-nya mati (atau payloadnya salah sintaks — lihat §5) dan semua tebakan sesudahnya tidak berarti.
- **#2 `1=2` (kontrol SALAH)** — membuktikan oracle-nya membedakan: kondisi yang *pasti* salah menghilangkan "Welcome back". Pasangan #1/#2 adalah kalibrasi; tanpa keduanya, satu "MUNCUL" tidak membuktikan apa-apa.
- **#3/#5/#7 (tebakan benar)** — masing-masing satu bit: karakter ke-1 = `s`, ke-2 = `3`, ke-3 = `c`.
- **#4/#6/#8 (tebakan salah, kontrol negatif per posisi)** — membuktikan "MUNCUL" pada #3/#5/#7 disebabkan oleh *nilai karakter yang tepat*, bukan karena kondisi `substr(...)` apa pun selalu benar (mis. query yang selalu mengembalikan baris apa pun kondisinya). Tanpa kontrol negatif per posisi, triager bisa berargumen oracle-nya selalu "MUNCUL" bila ada subquery.
- **Pembanding aman** — membuktikan perbaikan (parameterized query) menutup oracle ini sepenuhnya, bukan sekadar mengubah tampilannya.

### 4.4 Dua hal yang hanya terlihat bila isi dibaca, bukan panjangnya

1. **Panjang saja tidak cukup, tapi di sini panjang *ikut* bicara.** Berbeda dengan ronde 2 (wiener vs carlos: panjang sama persis 234 byte), di endpoint ini "MUNCUL" (482 kar.) vs "HILANG" (488 kar.) berbeda 6 karakter — karena teks penggantinya ("Selamat datang, pengunjung baru.") lebih panjang daripada "Welcome back". Panjang boleh dipakai sebagai *petunjuk awal*, tapi keputusan tetap dari **isi** ("Welcome back" ada/tidak): panjang yang sama di dua respons belum tentu berarti isi sama (ronde 2), dan panjang yang berbeda belum tentu berarti kondisi berbeda bila template berubah.
2. **Status tidak pernah berubah.** Semua 9 percobaan = 200. Hunter yang hanya menyortir berdasarkan Status di tabel Intruder/Repeater akan melihat 9 baris identik dan melewatkan temuan ini sepenuhnya. Di blind conditional responses, **kolom yang harus dibaca adalah isi body**.

---

## 5. Yang hampir salah — dua bug yang ditemukan dan diperbaiki di tengah jalan (bagian terpenting ronde ini)

Ronde 3 nyaris gagal dua kali, dan keduanya justru pelajaran paling "Mahir": blind oracle yang rusak **terlihat persis seperti "tidak ada celah"**.

### 5.1 Bug 1 — `SELECT id FROM tracking` (kolom `id` tidak ada)

Gejala: `TrackingId=abc123` (nilai asli yang *pasti* ada di tabel) mengembalikan "Pencarian selesai." — oracle mati total. Penyebab: tabel `tracking` saya buat sebagai `tracking(tracking_id, username)` — **tidak punya kolom `id`** — tapi query mode cookie saya tulis `SELECT id FROM tracking ...`. SQLite melempar `no such column: id`, handler menelan error (`except: pass` → `rows = []`), respons tetap 200 tanpa "Welcome back". Perbaikan: `SELECT username FROM tracking ...` (di `/blind-bool` dan `/blind-bool-aman`). Pelajaran: di endpoint yang menelan error, **satu kesalahan kolom membuat seluruh oracle terlihat mati** — dan dari luar, "oracle mati" tidak bisa dibedakan dari "tidak rentan". Satu-satunya yang membedakannya adalah memeriksa ulang query dan log server (di lab sendiri, itu mungkin; di program nyata, hunter tidak punya log server — makanya kalibrasi #1/#2 di §4.3 wajib dilakukan dulu).

### 5.2 Bug 2 — kutip penutup template dan `--` yang wajib (false negative yang senyap)

Gejala setelah Bug 1 diperbaiki: kontrol `1=1` → "Welcome back" (benar), kontrol `1=2` → hilang (benar), **tapi semua payload `substr(...)` → hilang, termasuk tebakan yang benar** (`'s'`, `'3'`, `'c'`). Driver sempat assert-gagal di posisi 1. Penyebab: template query aplikasi adalah `tracking_id = '<nilai>'` — ada **kutip penutup** setelah nilai. Payload kondisi yang berakhir dengan literal lengkap, mis. `...='s'`, menghasilkan SQL `...='s''` (kutip ganda) → SQLite error `unrecognized token: "'s''"` → ditelan → 0 baris → "Welcome back" hilang — **persis seperti kondisi SALAH**. Payload `1=1` lolos hanya karena kebetulan bentuknya: `abc123' AND '1'='1` berakhir di tengah literal (`'1` tanpa penutup), sehingga kutip template justru *menutup* literal itu menjadi `'1'` yang valid. Perbaikan: akhiri **semua** payload kondisional dengan `-- ` (komentar SQL) supaya kutip penutup template dikomentari: `...='s'-- `. Setelah itu semua 9 percobaan konsisten (exit 0). Pelajaran: **bila oracle selalu FALSE, curigai dulu sintaks payload sebelum menyimpulkan tidak ada celah** — false negative yang senyap adalah kegagalan paling berbahaya di blind SQLi, karena ia menghentikan pengujian tepat saat celah sebenarnya ada. Di laporan nyata, kalibrasi `1=1` vs `1=2` yang lolos tapi ekstraksi yang selalu gagal adalah sinyal untuk memeriksa sintaks, bukan untuk menutup temuan.

### 5.3 Bug 3 (kecil, bukan bug lab) — satuan panjang byte vs karakter

`repeater_blind.py` semula melabeli `len()` hasil decode sebagai "byte", padahal itu karakter (482 karakter = 488 byte; selisih 6 dari tiga "—"). Diperbaiki labelnya menjadi "karakter" dan diverifikasi silang dengan History (byte): entri #8/#10 = 488 byte untuk halaman yang sama yang Repeater ukur 482 karakter. Kesimpulan tidak berubah (semua perbandingan memakai satu satuan yang konsisten), tapi label yang salah bisa membuat triager gagal mereproduksi angka panjang.

---

## 6. Laporan triage-ready (11 baris + tabel) — dari temuan lab ini

> Laporan di bawah ini ditulis **seolah-olah untuk program nyata yang in-scope** (formatnya), tetapi **isinya hanya dari lab lokal** — tidak ada klaim tentang aplikasi nyata mana pun. Bila pola yang sama ditemukan di program nyata, laporan itu tinggal mengganti host, nilai cookie, dan bukti request/response dengan yang asli — strukturnya sudah sama.

1. **Ringkasan:** Blind SQL injection (CWE-89) di `GET /blind-bool` — cookie `TrackingId` ditempel langsung ke query SQL, dan respons menampilkan "Welcome back" hanya bila query mengembalikan baris, sehingga kondisi tentang data di database bisa dibaca satu bit per request.
2. **Akar masalah:** konkatenasi string di `SELECT username FROM tracking WHERE tracking_id = '<TrackingId>'` — input pengguna menjadi struktur SQL; error DB ditelan sehingga respons selalu HTTP 200 tanpa pesan error (yang justru memaksa teknik blind).
3. **Reproduksi (baseline):** kirim `GET /blind-bool` dengan `Cookie: TrackingId=abc123` → 200, "Welcome back" muncul (482 karakter / 488 byte).
4. **Reproduksi (kalibrasi):** `TrackingId=abc123' AND '1'='1'-- ` → "Welcome back" muncul; `... '1'='2'-- ` → hilang — oracle terbukti membedakan benar/salah, status selalu 200.
5. **Reproduksi (ekstraksi):** `TrackingId=abc123' AND (SELECT substr(password,1,1) FROM users WHERE username='administrator')='s'-- ` → muncul; `='a'-- ` → hilang; pola yang sama untuk posisi 2 (`'3'` muncul, `'a'` hilang) dan posisi 3 (`'c'` muncul, `'a'` hilang).
6. **Bukti perbedaan respons:** 9 percobaan Repeater (tabel di bawah) — 4× "MUNCUL" (482 kar.) vs 5× "HILANG" (488 kar.), status selalu 200; perbedaan hanya terlihat di isi body, bukan status.
7. **Dampak yang terbukti (minimum):** 3 karakter pertama password administrator terekstrak (`s3c`); pola yang sama mengekstrak karakter berikutnya tanpa batas (di lab yang sama, mode-`q` mengekstrak 15/15 karakter). Satu endpoint pencarian yang injectable dapat membaca seluruh isi database yang dapat diakses akun DB aplikasi.
8. **Dampak bila di program nyata yang in-scope:** kebocoran kredensial/data sensitif lintas tabel (CWE-89, Injection), eskalasi ke akun lain, dan — bila akun DB punya hak tulis — perubahan/penghapusan data; severity naik bila tabel kredensial terbukti terbaca.
9. **Yang TIDAK dibuktikan:** password lengkap lewat mode cookie ini (sengaja dibatasi 3 karakter — cukup membuktikan dampak), dan tidak ada data nyata yang disentuh (semua nilai dummy, lab lokal).
10. **Perbaikan:** parameterized query (`tracking_id = ?`) — terbukti di `/blind-bool-aman`: payload kontrol BENAR yang sama → "Welcome back" hilang; plus least privilege untuk akun DB (tanpa `SELECT` ke tabel kredensial) dan error generik.
11. **Bukti reproduksi terlampir:** pasangan request/response Repeater (baseline, kalibrasi benar/salah, 3 pasang benar/salah per posisi) + pembanding aman — lihat `lab-07/repeater-blind-output.txt` dan `lab-07/history.jsonl` entri #6–#10.

### Tabel bukti (ringkas — lengkapnya di `repeater-blind-output.txt`)

| # | Kondisi (cookie `TrackingId`) | Status | Panjang | "Welcome back" |
|---|---|---|---|---|
| 0 | `abc123` (baseline) | 200 | 482 kar. / 488 byte | MUNCUL |
| 1 | `1=1` (kontrol benar) | 200 | 482 kar. / 488 byte | MUNCUL |
| 2 | `1=2` (kontrol salah) | 200 | 488 kar. / 494 byte | HILANG |
| 3 | pos1 `='s'` | 200 | 482 kar. / 488 byte | MUNCUL |
| 4 | pos1 `='a'` | 200 | 488 kar. / 494 byte | HILANG |
| 5 | pos2 `='3'` | 200 | 482 kar. / 488 byte | MUNCUL |
| 6 | pos2 `='a'` | 200 | 488 kar. / 494 byte | HILANG |
| 7 | pos3 `='c'` | 200 | 482 kar. / 488 byte | MUNCUL |
| 8 | pos3 `='a'` | 200 | 488 kar. / 494 byte | HILANG |

---

## 7. Kuis Space — verifikasi (bukan sekadar hafalan)

**Pertanyaan:** Di HTTP History ada request `POST /api/profile` saat mengubah nama pengguna; respons 200 menampilkan data profil; di Repeater, ubah parameter `role` dari `"user"` menjadi `"admin"` → respons berubah menampilkan panel admin, tapi belum yakin apakah bug nyata atau hanya perubahan tampilan. Langkah workflow Proxy–History–Repeater paling tepat selanjutnya?

**Jawaban benar: opsi 1** — ulangi di Repeater dengan nilai `role` lain — nilai asli `"user"` dan nilai tidak valid — bandingkan responsnya, periksa apakah perubahan benar-benar memengaruhi otorisasi di server, lalu simpan pasangan request/response itu sebagai bukti reproduksi.

**Verifikasi jawaban — lab ini MELAKUKAN persis opsi 1** (`python3 quiz_verify.py --tee quiz-verify-output.txt`, exit 0, sesi yang sama `Cookie: session=wiener` di semua request; `POST /api/profile` juga terekam di History entri #9: 200, 622 byte):

| Bagian opsi 1 | Yang dilakukan di lab | Hasil |
|---|---|---|
| Nilai asli `"user"` | Langkah 1: `POST {"name":"wiener","role":"user"}` | 200, 547 kar., panel admin **tidak ada** (profil biasa) |
| Nilai uji `"admin"` | Langkah 2: `POST {"role":"admin"}` | 200, 616 kar., panel admin **MUNCUL** |
| Nilai tidak valid | Langkah 3: `POST {"role":"superuser"}` | 200, 598 kar., panel **tidak ada**, teks "Role tidak dikenal" — server membedakan nilai |
| Periksa otorisasi di server | Langkah 4: `GET /api/admin` (sesi yang sama) | **403**, "akses admin ditolak (role server-side: user)" — otorisasi **tidak berubah** |
| Simpan sebagai bukti reproduksi | Langkah 5: ulangi `role="admin"` → panel muncul lagi (616 kar., konsisten); `GET /api/admin` tetap 403 | Reproduksibel; pasangan request/response tersimpan di `quiz-verify-output.txt` + History #9 |

**Kesimpulan kuis:** panel admin yang muncul di respons profil adalah **perubahan tampilan saja, bukan privilege escalation** — di lab ini. Tanpa langkah 4 (cek otorisasi server), laporan "role=admin → panel admin muncul" akan menyesatkan triager dan bisa ditolak sebagai temuan kosmetik. Sebaliknya, bila `GET /api/admin` ternyata 200 setelah `role=admin`, itulah bukti otorisasi server benar-benar berubah — dan laporan itu menjadi temuan akses kontrol yang sesungguhnya. Opsi 1 benar justru karena ia **tidak mengasumsikan** arah mana pun: ia menguji kedua kemungkinan (tampilan vs otorisasi) dan menyimpan buktinya.

Alasan opsi lain salah (menurut logika yang sama): langsung melapor dari satu perubahan tampilan belum membuktikan dampak (bisa kosmetik); berhenti tanpa nilai pembanding (asli + tidak valid) membuat triager tidak bisa membedakan "parameter mengontrol otorisasi" dari "parameter hanya direfleksikan di tampilan" — beda yang sama seperti ronde 1 (refleksi) vs ronde 2 (kontrol data).

---

## 8. Jurnal

- **Konsep yang dikuasai:** workflow Proxy → History → Repeater untuk blind SQLi conditional responses (temukan request + cookie di History → baseline di Repeater → satu kondisi per kiriman → baca oracle dari ada/tidaknya "Welcome back"); kalibrasi benar/salah sebelum ekstraksi; kontrol negatif per posisi; beda "tampilan berubah" vs "otorisasi berubah" (kuis); kapan Repeater cukup dan kapan perlu Intruder (di bawah).
- **Refleksi — kapan Repeater sudah cukup, kapan perlu Intruder:** Repeater cukup bila **jumlah tebakan kecil dan setiap tebakan butuh penalaran** — di sini 9 kiriman manual (3 karakter × benar/salah + 2 kontrol + baseline) sudah membuktikan oracle dan mengekstrak `s3c`; menulis payload satu per satu justru memaksa saya memahami sintaksnya (dan menemukan bug `--` di §5.2 — Intruder tidak akan memberi pelajaran itu, ia hanya mengulang pola yang sudah benar). Intruder baru diperlukan bila **ruang pencariannya besar dan polanya sudah pasti benar**: mengekstrak 15 karakter penuh dengan charset 38 (ratusan request), enumerasi `id=1..1000`, atau daftar password — di situlah Sniper + sortir Length/Status menemukan anomali massal, lalu anomali itu **dibuktikan satu per satu di Repeater** sebelum dilapor. Aturannya: Repeater untuk *membuktikan*, Intruder untuk *mencari dalam jumlah besar*; laporan hanya berisi yang sudah dibuktikan di Repeater.
- **Prasyarat terpenuhi:** ronde 1–2 (Proxy/History/Repeater), SQL dasar (`substr`, subquery, komentar `--`), HTTP mentah (cookie, status, isi body), Python stdlib untuk lab pengganti; Lesson 3 Ronde 1–3 (union/error/blind boolean/time-based — oracle yang sama, kanal yang berbeda).
- **Bukti lab:** `lab-03/app_r3.py` (mode cookie `TrackingId` + `/api/profile` + `/api/admin`, regresi Lesson 3 lulus), `lab-03/exploit-r3-regression-r7.txt`, `lab-07/proxy.py` (allowlist +8767), `lab-07/history.jsonl` (entri #6–#10), `lab-07/proxy-ronde3.log`, `lab-07/repeater_blind.py` + `repeater-blind-output.txt` (exit 0, `s3c`), `lab-07/quiz_verify.py` + `quiz-verify-output.txt` (exit 0). Semua run terhadap `127.0.0.1` saja; server lab yang saya nyalakan (8767 + proxy 18080) dimatikan setelah run (tes koneksi setelah kill: 000). Catatan: `lab-07/app.py` (18007) dan `lab-03/app.py` (8765) sudah berjalan saat saya tiba dan ditemukan sudah berhenti saat saya selesai — saya tidak sengaja mematikannya; penyebab pastinya tidak saya ketahui (kemungkinan pembersihan sesi eksekusi), jadi saya mencatatnya apa adanya, bukan mengklaim sudah mematikannya dengan sengaja.
- **Keterbatasan yang diakui:** tidak memakai Burp Suite asli (tidak tersedia di VM) dan tidak mengerjakan lab PortSwigger yang sebenarnya (butuh browser + Burp); lab pengganti tidak meniru Intercept on, CA HTTPS, maupun UI Target Scope. Bukti blind SQLi hanya berlaku untuk aplikasi lab lokal yang sengaja dibuat rentan — bukan bukti tentang aplikasi nyata mana pun. Ekstraksi dibatasi 3 karakter sesuai tugas (password lengkap sudah dibuktikan Lesson 3 Ronde 3 lewat mode-`q`, 15/15 karakter).
- **Yang bisa saya jelaskan ulang (uji pemahaman sendiri):**
  1. **Apa itu blind conditional response, dalam satu kalimat?** Aplikasi tidak menampilkan hasil query, tapi perilakunya (ada/tidaknya satu teks) bergantung pada apakah query mengembalikan baris — dan perilaku itu dijadikan oracle benar/salah.
  2. **Mengapa status 200 di semua percobaan bukan berarti "tidak ada temuan"?** Karena oracle-nya ada di *isi* body, bukan status — triase yang hanya membaca status akan melewatkannya.
  3. **Mengapa `--` wajib di payload kondisi yang berakhir dengan literal lengkap?** Karena template query menambahkan kutip penutup; tanpa `--`, kutip itu menutup literal menjadi `''` ganda → error SQL → ditelan → 0 baris → terlihat seperti kondisi salah (§5.2).
  4. **Mengapa kontrol negatif per posisi (`'a'`) wajib ada?** Karena tanpa itu, "MUNCUL" bisa berarti oracle selalu benar bila ada subquery — bukan karena karakter yang ditebak tepat.
  5. **Mengapa panel admin di respons profil belum tentu privilege escalation?** Karena tampilan bisa dirender dari parameter request sementara otorisasi diperiksa dari role server-side — hanya endpoint terproteksi (`GET /api/admin`) yang membuktikan yang kedua (§7).
  6. **Kapan Repeater tidak cukup?** Saat ruang pencarian besar dan pola sudah pasti (ratusan request) — Intruder mencari massal, Repeater membuktikan satu per satu (lihat refleksi di atas).
- **Ronde berikutnya:** Ronde 3 adalah ronde **Mahir** (terakhir) untuk Lesson 7 — workflow Proxy → History → Repeater kini terbukti di 3 pola (refleksi, IDOR, blind boolean). Langkah lanjut yang dicatat sebagai pendalaman (bukan lesson ini): Intruder Cluster bomb untuk ekstraksi penuh, binary search `SUBSTRING > 'm'` untuk memotong ~38 tebakan/karakter menjadi ~6, dan OAST bila query berjalan asinkron sehingga waktu pun tidak terlihat.

---

## 9. Referensi

1. PortSwigger — Blind SQL injection (conditional responses, conditional errors, time delays) https://portswigger.net/web-security/sql-injection/blind
2. PortSwigger — SQL injection UNION attacks https://portswigger.net/web-security/sql-injection/union-attacks
3. OWASP — SQL Injection Prevention Cheat Sheet https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet
4. Ronde 1–2 lesson ini: `lesson-07-burp-ronde-1.md`, `lesson-07-burp-ronde-2.md`
5. Lesson 3 Ronde 1–3 (teknik SQLi yang sama, kanal berbeda): `lesson-03-sqli-ronde-1.md`, `lesson-03-sqli-ronde-2.md`, `lab-03/exploit_r3.py` + `lab-03/exploit-r3-output.txt`
6. Lab lokal ronde 3: `lab-03/app_r3.py`, `lab-07/proxy.py`, `lab-07/repeater_blind.py`, `lab-07/quiz_verify.py`, `lab-07/history.jsonl`, `lab-07/repeater-blind-output.txt`, `lab-07/quiz-verify-output.txt`, `lab-03/exploit-r3-regression-r7.txt`
