# Computer Security — Hari 1, Ronde 3 (Mahir) — Lesson 8

- **ID:** 8
- **Jalur:** Triage, Laporan & Validasi
- **Judul:** Gerbang 7 Pertanyaan: membunuh temuan lemah sebelum menulis satu kata pun
- **Tanggal studi:** 2026-11-22
- **Status:** Selesai (Ronde 3 — Mahir) — triase sprint 30 menit atas 3 temuan berbeda dari lab lokal: 1 lolos, 2 dibunuh
- **Aturan keras yang dipatuhi:** TIDAK ADA scan/test terhadap target apa pun. Hanya aplikasi lab lokal milik sendiri (`lab-07/app.py` di `127.0.0.1:18007` dan `lab-03/app.py` di `127.0.0.1:8765`) + analisis pasif. Tidak ada target nyata yang disentuh.

---

## 1. Review Ronde 1 & Ronde 2 — apa yang dibawa ke Ronde 3

- **Ronde 1** (`lesson-08-triage-ronde-1.md`): membangun Gerbang 7 Pertanyaan dari `~/workspace/custom-skills/web3-bug-bounty-hunting/reference/05-triage-report.md` dan mengujinya **secara retrospektif** pada tiga disclosure publik HackerOne (IBM Blind SQLi #4152726 — Critical; Starbucks SQLi #531051; Shopify Stored XSS #1147433 — Medium, bounty $5.300). Aturan emas: satu jawaban salah = STOP, jangan tulis laporan.
- **Ronde 2** (`lesson-08-triage-ronde-2.md`): menerapkan gerbang ke **satu temuan dalam tiga varian** (reflected XSS lab-07: URL berbahaya lolos 7/7; self-XSS dibunuh; ubah-judul-tab + salin manual dibunuh). Pelajarannya: refleksi yang sama persis bisa valid atau tidak valid — yang membedakan adalah *di sesi siapa* ia tereksekusi dan *apa* yang bisa dilakukan penyerang setelahnya.
- **Ronde 3 (ini, review round — Mahir):** naik satu tingkat — bukan lagi satu temuan tiga varian, melainkan **tiga temuan yang berbeda jenis** dalam sprint triase 30 menit (15 menit kumpul kandidat + 15 menit uji gerbang), dengan gerbang versi tugas yang lebih tajam: ada pertanyaan eksplisit tentang **mitigasi yang membatalkan dampak** dan tentang **layak dilaporkan vs duplikat/noise**. Targetnya bukan membuktikan bug-nya nyata (itu sudah dibuktikan ronde 1–2), melainkan memutuskan **mana yang layak menghabiskan waktu menulis laporan dan mana yang dibunuh di menit ke-15**.

---

## 2. LATIHAN — 15 menit pertama: 3 kandidat temuan dari lab lokal

### Substitusi yang jujur

Tugas menyebut lab PortSwigger Practitioner (butuh browser live, tidak tersedia bagi subagent ini). Substitusinya: **versi lokal dari pola yang sama** di aplikasi lab-07/lab-03 yang dibangun di ronde-ronde sebelumnya — pola refleksi dan pola error SQL-nya identik dengan pola lab PortSwigger. Yang dibuktikan di sini adalah sisi server (refleksi utuh / error utuh sampai ke halaman "korban") dengan `curl` sebagai korban segar (tanpa cookie, permintaan terpisah). Batas bukti: eksekusi JavaScript tidak dijalankan di browser nyata dalam sesi ini — yang dibuktikan adalah payload `<script>` utuh sampai ke HTML halaman korban, dan browser yang membuka URL itu akan mem-parse/mengeksekusi tag `<script>` tersebut di origin korban.

### Kandidat 1 — Temuan utama: Reflected XSS di lab-07 (`/search`)

Payload **fresh ronde 3** (berbeda dari ronde 2 yang memakai `alert(document.domain)`): `<script>alert(document.cookie)</script>` — dipilih karena langsung menguji akses cookie di konteks korban, bukan sekadar eksekusi.

Bukti lab (dijalankan 2026-11-22 ~10:50 WIB, server lab-07 fresh):

```
--- percobaan 1/2/3 (korban segar, tanpa cookie):
GET /search?q=%3Cscript%3Ealert(document.cookie)%3C%2Fscript%3E
→ <script>alert(document.cookie)</script>   (3/3, verbatim)
--- kontrol korban bersih:
GET /search?q=jaket → 0 tag <script>, 0 "alert"
--- varian kedua (event handler, tanpa tag script):
GET /search?q=%3Cimg%20src%3Dx%20onerror%3Dalert(1)%3E
→ <img src=x onerror=alert(1)>   (terefleksi utuh juga)
```

### Kandidat 2 — Temuan sampingan: pesan error lab-03 membocorkan query SQL lengkap

`GET /search?q='` ke lab-03 mengembalikan **HTTP 500** yang menampilkan error SQLite verbatim **plus query SQL lengkap**:

```
<h2>Database error</h2><pre>unrecognized token: "'"</pre>
<p>Query: <code>SELECT id, name, price FROM products WHERE name LIKE '%'%'</code></p>
```

Bukti lab: bocoran yang sama persis muncul **2/2 pengulangan**; kontrol query normal (`q=Kopi`) mengembalikan 0 "Database error". Bonus observasi dari header respons (kedua lab): `Server: BaseHTTP/0.6 Python/3.12.3`, **tanpa** `Content-Security-Policy`, tanpa `X-Content-Type-Options`, tanpa `X-Frame-Options` — tidak ada header mitigasi apa pun (dipakai untuk Q5 Kandidat 1 di bawah).

### Kandidat 3 — Temuan meragukan: self-XSS (tempel JS ke konsol DevTools sendiri)

Penyerang menempelkan kode JS ke konsol DevTools browsernya sendiri dan kode itu berjalan — **di sesinya sendiri**. Tidak ada request HTTP yang membawa payload ke korban mana pun, dan tidak ada URL yang bisa dikirim: korban yang membuka URL lab normal mendapat halaman bersih (kontrol: `GET /search?q=jaket` → 0 "alert"). Satu-satunya cara korban "terkena" adalah korban sendiri menempelkan kode itu ke konsolnya. Ini adalah pola yang sama dengan Varian 2 ronde 2 — sengaja dimasukkan lagi sebagai kandidat meragukan untuk diuji ulang dengan gerbang versi tugas.

### Catatan pendukung (bukan kandidat ronde ini)

Blind SQLi time-based lab-03 masih bekerja dan dicatat sebagai bukti pendukung, bukan kandidat: `q=%' AND sleep_ms(500)-- ` → respons **2,503 detik** vs query normal **0,007 detik** (sleep dieksekusi per baris — 5 baris × 500 ms ≈ 2,5 detik). Ini memperkuat bahwa bocoran error Kandidat 2 bukan teori: lab-03 memang injectable. Tetapi Kandidat 2 tetap dinilai sebagai laporan mandiri di bawah, bukan sebagai SQLi itu sendiri.

---

## 3. LATIHAN — 15 menit kedua: Gerbang 7 Pertanyaan versi tugas

Gerbang yang dipakai adalah 7 pertanyaan dari tugas (setara dengan gerbang ronde 1–2, dengan dua penajaman baru: Q5 mitigasi dan Q7 kelayakan laporan):

| # | Pertanyaan gerbang |
|---|---|
| Q1 | Dapat direproduksi konsisten? |
| Q2 | In-scope? |
| Q3 | Ada dampak nyata pada pengguna lain? |
| Q4 | Butuh interaksi korban yang realistis? |
| Q5 | Ada mitigasi yang membatalkan dampak? ⚠️ TERBALIK: **Ya = gagal** (ada mitigasi yang membatalkan), **Tidak = lolos** |
| Q6 | Bukti cukup, bukan sekadar teori? |
| Q7 | Layak dilaporkan, bukan duplikat/noise? |

Catatan baca tabel: kolom "Ya/Tidak" menjawab pertanyaan apa adanya; kolom "Lolos/Gagal" menafsirkannya (khusus Q5, "Tidak" berarti lolos). Satu Gagal = DIBUNUH, sesuai aturan emas ronde 1.

### Kandidat 1 — Reflected XSS lab-07 (URL berbahaya, korban klik)

| # | Pertanyaan | Ya/Tidak | Bukti satu baris |
|---|---|---|---|
| Q1 | Dapat direproduksi konsisten? | **Ya** | Payload `<script>alert(document.cookie)</script>` terefleksi verbatim 3/3 permintaan korban segar tanpa cookie; varian `<img onerror>` juga utuh. |
| Q2 | In-scope? | **Ya** | Endpoint `/search` aplikasi lab sendiri (in-scope latihan); refleksi tanpa escaping adalah kerentanan, bukan fitur. |
| Q3 | Ada dampak nyata pada pengguna lain? | **Ya** | JS tereksekusi di origin dan sesi korban lain, dengan akses `document.cookie` — jalur standar pencurian sesi / aksi atas nama korban. |
| Q4 | Butuh interaksi korban yang realistis? | **Ya** | Korban cukup mengklik satu tautan yang dikirim penyerang — interaksi standar reflected XSS. |
| Q5 | Ada mitigasi yang membatalkan dampak? | **Tidak** → lolos | Tidak ada CSP/header mitigasi apa pun (header hanya `Server: BaseHTTP/0.6 Python/3.12.3`); `html.escape` diimpor di `app.py` tetapi sengaja tidak dipakai di `/search`. |
| Q6 | Bukti cukup, bukan sekadar teori? | **Ya** | URL persis + respons korban berisi payload utuh 3/3 + kontrol bersih (`q=jaket` → 0 `<script>`). |
| Q7 | Layak dilaporkan, bukan duplikat/noise? | **Ya** | Temuan lokal baru, belum pernah dilaporkan; payload ronde 3 (cookie) berbeda dari ronde 2, bukan duplikat. |

**Verdict: LOLOS 7/7 → satu-satunya yang dibuatkan draf laporan.** (Lihat §4.)

### Kandidat 2 — Error lab-03 membocorkan query SQL (sebagai laporan mandiri)

| # | Pertanyaan | Ya/Tidak | Bukti satu baris |
|---|---|---|---|
| Q1 | Dapat direproduksi konsisten? | **Ya** | Error + query lengkap yang sama persis muncul 2/2 pengulangan; kontrol normal 0 error. |
| Q2 | In-scope? | **Ya** | Endpoint `/search` aplikasi lab sendiri (in-scope latihan). |
| Q3 | Ada dampak nyata pada pengguna lain? | **Tidak** | Yang bocor hanya struktur query (`products`/`name`/`price`) + teks error SQLite — tidak ada data pengguna lain yang bocor dari respons ini saja; dampaknya tidak langsung. |
| Q4 | Butuh interaksi korban yang realistis? | **Ya** | Tidak butuh interaksi korban sama sekali — penyerang memicu error itu sendiri. |
| Q5 | Ada mitigasi yang membatalkan dampak? | **Tidak** → lolos | Error masih dibocorkan verbatim (HTTP 500 berisi query lengkap); tidak ada mitigasi. |
| Q6 | Bukti cukup, bukan sekadar teori? | **Ya** | Respons 500 lengkap tersimpan (error + query utuh), bisa diulang siapa pun. |
| Q7 | Layak dilaporkan, bukan duplikat/noise? | **Tidak** | Sebagai laporan mandiri nilainya noise: ini adalah gejala dari SQLi lab-03 itu sendiri, bukan temuan terpisah — melaporkannya sendiri = duplikat dari temuan SQLi. |

**Verdict: DIBUNUH sebagai laporan mandiri — gagal di Q3 dan Q7.** Datanya TIDAK dibuang: bocoran ini disimpan sebagai **bukti pendukung** untuk temuan SQLi lab-03 (membuktikan injectability + struktur query), bukan sebagai laporan sendiri. Inilah beda Q7 ronde 3 dengan ronde 2: temuan yang teknisnya benar tetap bisa dibunuh karena tidak layak berdiri sendiri.

### Kandidat 3 — Self-XSS (tempel JS ke konsol DevTools sendiri)

| # | Pertanyaan | Ya/Tidak | Bukti satu baris |
|---|---|---|---|
| Q1 | Dapat direproduksi konsisten? | **Tidak** | Tidak ada cara mereproduksi eksekusi di sesi korban lain — kontrol korban bersih (0 "alert" pada URL lab normal); yang konsisten hanya eksekusi di browser sendiri. |
| Q2 | In-scope? | **Ya** | Aplikasi lab sendiri (in-scope latihan) — tetapi ini tidak menyelamatkannya karena Q1/Q3/Q4 sudah gagal. |
| Q3 | Ada dampak nyata pada pengguna lain? | **Tidak** | Eksekusi hanya di sesi penyerang sendiri; tidak ada data/sesi korban lain yang tersentuh. |
| Q4 | Butuh interaksi korban yang realistis? | **Tidak** | Membutuhkan korban secara sukarela menempelkan kode asing ke konsol DevTools-nya — interaksi yang tidak bisa dipaksakan penyerang. |
| Q5 | Ada mitigasi yang membatalkan dampak? | **Tidak** → lolos | Tidak ada mitigasi yang relevan — karena memang tidak ada jalur serangan yang perlu dimitigasi. |
| Q6 | Bukti cukup, bukan sekadar teori? | **Tidak** | Yang bisa ditunjukkan hanya eksekusi di browser sendiri, bukan bukti serangan terhadap korban lain (tidak ada respons server korban). |
| Q7 | Layak dilaporkan, bukan duplikat/noise? | **Tidak** | Self-XSS adalah non-issue yang dikenal program bounty — melaporkannya = noise yang merusak rasio validitas. |

**Verdict: DIBUNUH — gagal di Q1, Q3, Q4, Q6, Q7.**

### Ringkasan triase (sprint 30 menit)

| Kandidat | Hasil | Gagal di |
|---|---|---|
| 1 — Reflected XSS lab-07 (`alert(document.cookie)`, URL berbahaya) | **LOLOS 7/7 → laporkan** | — |
| 2 — Error lab-03 bocorkan query SQL (laporan mandiri) | **DIBUNUH** | Q3, Q7 → disimpan sebagai bukti pendukung SQLi |
| 3 — Self-XSS (tempel ke konsol sendiri) | **DIBUNUH** | Q1, Q3, Q4, Q6, Q7 |

---

## 4. Draf laporan mini — hanya untuk Kandidat 1 (satu-satunya yang lolos)

**Judul:** `GET /search?q=...` merefleksikan input tanpa escaping sehingga penyerang dapat mengeksekusi JavaScript dan membaca cookie di sesi korban lain.

**Isi (4 kalimat):** Membuka `http://127.0.0.1:18007/search?q=%3Cscript%3Ealert(document.cookie)%3C%2Fscript%3E` sebagai korban segar (tanpa cookie) menampilkan halaman yang berisi `<script>alert(document.cookie)</script>` utuh, dan pengulangan yang sama berhasil 3/3 kali sementara pencarian normal (`q=jaket`) mengembalikan halaman bersih tanpa tag `<script>` apa pun. Dampaknya: JavaScript penyerang tereksekusi di origin aplikasi dalam sesi korban, sehingga pada aplikasi nyata pola ini menjadi jalur pencurian sesi dan aksi atas nama korban, dengan severity konservatif Medium di konteks lab ini karena lab tidak punya autentikasi, cookie sesi, atau data sensitif yang bisa dicuri. Akar masalahnya adalah handler `/search` di `lab-07/app.py` yang menyisipkan `term` langsung ke HTML tanpa `html.escape`, padahal modul `html` sudah diimpor di file yang sama, dan respons juga tidak membawa `Content-Security-Policy` atau header mitigasi lain. Perbaikannya: escape `term` dengan `html.escape()` sebelum refleksi dan tambahkan `Content-Security-Policy` sebagai pertahanan berlapis.

---

## 5. Kuis Space

**Pertanyaan:** Kolom pencarian memantulkan input sebagai HTML; payload XSS dieksekusi di browsermu sendiri, tapi tidak tersimpan di server, tidak muncul untuk pengguna lain, tidak bisa dikirim lewat URL karena aplikasi menghapus karakter berbahaya dari parameter URL; satu-satunya cara korban terkena adalah korban sendiri membuka DevTools dan menempelkan payload manual. Keputusan triase paling tepat sebelum menulis laporan?

**Jawaban benar: opsi 1 — bunuh temuan ini dan jangan laporkan, karena gagal pada reproduksi berdampak ke korban lain, dampak nyata, dan skenario eksploitasi yang realistis.**

**Verifikasi (dengan gerbang versi tugas):** Ini adalah Kandidat 3 di atas — Q1 gagal (tidak ada reproduksi eksekusi di sesi korban lain; kontrol korban bersih), Q3 gagal (tidak ada pengguna lain yang terdampak), Q4 gagal (korban harus menempelkan payload ke DevTools sendiri — bukan interaksi yang bisa dipaksakan penyerang), Q6 gagal (tidak ada PoC serangan ke korban, hanya eksekusi di browser sendiri). Empat kegagalan gerbang sebelum satu kata laporan ditulis — persis aturan emas ronde 1 ("ONE wrong answer = STOP").

**Kejujuran soal premis kuis vs lab:** premis "aplikasi menghapus karakter berbahaya dari parameter URL" **tidak berlaku** di lab-07 ronde ini — lab-07 justru merefleksikan payload verbatim lewat URL (itulah Kandidat 1, yang lolos). Skenario kuis adalah aplikasi hipotetis yang berbeda (dengan sanitasi URL), dan verdict-nya tetap sama: selama satu-satunya jalur ke korban adalah korban menyerang dirinya sendiri, temuan itu dibunuh apa pun bentuk refleksinya.

---

## 6. Jurnal

### Konsep

Ronde 2 mengajarkan bahwa **satu bug bisa valid atau tidak tergantung sudut triase**; ronde 3 mengajarkan langkah berikutnya: **temuan yang teknisnya benar pun bisa dibunuh** — Kandidat 2 (error bocor query) direproduksi sempurna dan terbukti, tetapi dibunuh di Q3/Q7 karena tidak ada dampak langsung ke pengguna lain dan karena ia duplikat dari temuan SQLi yang sama. Triase Practitioner bukan sekadar "apakah ini bug", melainkan tiga saringan berurutan: (a) apakah penyerang nyata bisa menyakiti korban nyata, (b) apakah dampaknya berdiri sendiri atau hanya gejala dari temuan lain, (c) apakah program akan membayar laporan ini atau menutupnya sebagai noise/duplikat. Dua penajaman baru ronde 3 — Q5 mitigasi dan Q7 kelayakan laporan — adalah saringan (b) dan (c) itu, dan keduanya butuh jawaban yang berlawanan arah dengan intuisi awal (Q5 "Tidak" = lolos; Q7 menuntut kejujuran soal nilai laporan, bukan soal kebenaran teknis).

### Prasyarat (untuk bisa memakai gerbang ini)

1. Pisahkan **bukti teknis** (refleksi/error terjadi) dari **klaim dampak** (siapa yang dirugikan dan bagaimana) — Kandidat 2 menunjukkan keduanya bisa berbeda arah.
2. Uji dari sisi **korban segar** (tanpa cookie, permintaan terpisah), bukan dari sisi penyerang — Kandidat 1 vs Kandidat 3 dibedakan oleh ini.
3. Tanyakan Q7 dengan jujur: "kalau triager menutup ini sebagai duplikat/informational, apakah aku terkejut?" — kalau jawabannya tidak, jangan jadikan laporan mandiri; simpan sebagai bukti pendukung.
4. Catat mitigasi yang **tidak ada** sama eksplisitnya dengan yang ada — "tidak ada CSP" adalah bukti Q5, bukan kekosongan data.

### Dampak realistis

- Untuk hunter: membunuh Kandidat 2 dan 3 di menit ke-15 menghemat dua laporan yang hampir pasti ditolak/diduplikat dan melindungi rasio validitas (target Immunefi 70%+ dari ronde 1); hanya Kandidat 1 yang layak menghabiskan waktu menulis.
- Untuk kredibilitas: mengajukan self-XSS sebagai temuan adalah sinyal ke triager bahwa pelapor tidak membedakan "kode berjalan" dari "korban dirugikan" — kesalahan yang merusak kepercayaan lebih dari sekadar satu penolakan.
- Untuk efisiensi: draf laporan mini 4 kalimat untuk Kandidat 1 sudah berisi judul, reproduksi, dampak, akar masalah, dan perbaikan — cukup untuk diajukan sebagai laporan lab; pada program nyata, draf yang sama tinggal ditambah langkah reproduksi bernomor dan screenshot respons korban.
- Batas jujur: severity Medium untuk Kandidat 1 dinyatakan konservatif karena lab ini tidak punya sesi/data nyata untuk dicuri; pada aplikasi nyata dengan sesi, pola yang sama biasanya dinilai lebih tinggi — severity akhir tetap wewenang program.

---

## Refleksi

Perbedaan paling besar antara Ronde 2 dan Ronde 3: di Ronde 2 pertanyaannya adalah "varian mana dari satu bug yang layak dilaporkan", sedangkan di Ronde 3 pertanyaannya adalah "dari tiga temuan yang berbeda jenis — utama, sampingan, dan meragukan — mana yang layak jadi laporan, mana yang hanya bukti pendukung, dan mana yang noise". Ronde 2 membunuh berdasarkan *jalur serangan*; Ronde 3 membunuh juga berdasarkan *nilai laporan* (Q7): temuan sampingan yang benar secara teknis tetap dibunuh sebagai laporan mandiri kalau ia hanya gejala dari temuan yang lebih besar. Itulah triase tingkat Mahir: bukan membuktikan bug-nya nyata, melainkan memutuskan apa yang pantas ditulis — dan berani membunuh temuan sendiri sebelum triager yang membunuhnya.

---

## Sumber

1. `~/workspace/brio-belajar/bounty-security/2026-11-22/lesson-08-triage-ronde-1.md` — Gerbang 7 Pertanyaan + 3 disclosure HackerOne (IBM #4152726, Starbucks #531051, Shopify #1147433)
2. `~/workspace/brio-belajar/bounty-security/2026-11-22/lesson-08-triage-ronde-2.md` — tiga varian reflected XSS, satu lolos dua dibunuh
3. `~/workspace/custom-skills/web3-bug-bounty-hunting/reference/05-triage-report.md` — "THE 7-QUESTION GATE", severity matrix, template laporan (dibaca sebagai markdown; tidak ada script dijalankan)
4. `~/workspace/brio-belajar/bounty-security/2026-11-22/lab-07/app.py` — aplikasi lab lokal (milik sendiri, `127.0.0.1:18007`), endpoint `/search` merefleksikan `q` tanpa escaping; `/my-account` IDOR ronde 2 tidak dipakai ronde ini
5. `~/workspace/brio-belajar/bounty-security/2026-11-22/lab-03/app.py` — aplikasi lab lokal (milik sendiri, `127.0.0.1:8765`), endpoint `/search` rentan SQLi + error verbatim; `/aman` berparameter sebagai pembanding

## Catatan substitusi / batas bukti

- Lab PortSwigger Practitioner XSS butuh browser live yang tidak tersedia bagi subagent ini; diganti dengan versi lokal dari pola yang sama di aplikasi lab-07/lab-03 — substitusi dinyatakan jujur, bukan disamarkan.
- Bukti eksekusi: yang dibuktikan dengan `curl` adalah payload `<script>` utuh sampai ke HTML halaman "korban" segar (3/3 pengulangan untuk Kandidat 1; 2/2 untuk error Kandidat 2); eksekusi JavaScript di browser nyata tidak dijalankan/diklaim dengan screenshot dalam sesi ini — eksekusi mengikuti parsing `<script>` standar oleh browser yang membuka URL korban.
- Premis kuis ("aplikasi menghapus karakter berbahaya dari parameter URL") tidak berlaku di lab-07 — dicatat eksplisit di §5, bukan disamarkan; verdict kuis tidak bergantung pada premis itu.
- Server lab dimatikan setelah studi selesai; tidak ada scan/test terhadap target apa pun; tidak ada tool khusus yang dipakai; semua pengujian terhadap `127.0.0.1` milik sendiri.
