# Bounty-Security — Hari 1, Ronde 2 — Lesson 8

- **ID:** 8
- **Jalur:** Triage, Laporan & Validasi
- **Judul:** Gerbang 7 Pertanyaan: membunuh temuan lemah sebelum menulis satu kata pun
- **Tanggal studi:** 2026-11-22
- **Status:** Selesai (Ronde 2) — tiga varian dari satu temuan diuji dengan gerbang, satu lolos, dua dibunuh
- **Aturan keras yang dipatuhi:** TIDAK ADA scan/test terhadap target apa pun. Hanya aplikasi lab lokal milik sendiri (`lab-07/app.py`, `127.0.0.1:18007`) + analisis pasif. Tidak ada target nyata yang disentuh.

---

## 1. Review Ronde 1 — apa yang dibawa ke Ronde 2

Ronde 1 (file `lesson-08-triage-ronde-1.md`) membangun Gerbang 7 Pertanyaan dari `~/workspace/custom-skills/web3-bug-bounty-hunting/reference/05-triage-report.md` dan mengujinya **secara retrospektif** pada tiga disclosure publik HackerOne (IBM Blind SQLi #4152726 — Critical; Starbucks SQLi #531051 — ekstraksi ~1 juta baris; Shopify Stored XSS #1147433 — Medium CVSS 5.4, bounty $5.300). Aturan emasnya: satu jawaban salah = STOP, jangan tulis laporan. Target triager Immunefi: rasio valid 70%+; lebih baik 3 laporan valid daripada 10 laporan invalid.

Ronde 2 membalik arahnya: bukan lagi menilai laporan orang lain, melainkan **menerapkan gerbang itu ke satu temuan sendiri** — reflected XSS di aplikasi lab lokal — dalam tiga varian yang berbeda sudut triasenya. Gerbang yang dipakai di ronde ini adalah versi yang dirumuskan tugas (setara dengan gerbang ronde 1, dinyatakan dalam bahasa web bounty):

| # | Pertanyaan gerbang |
|---|---|
| Q1 | Apakah dapat direproduksi konsisten? |
| Q2 | Apakah dampaknya nyata di luar akun sendiri? |
| Q3 | Apakah eksploitasi oleh penyerang nyata itu realistis? |
| Q4 | Apakah in-scope dan bukan perilaku yang memang dimaksud? |
| Q5 | Apakah bukan duplikat / temuan yang sudah diketahui? |
| Q6 | Apakah ada bukti PoC yang jelas? |
| Q7 | Apakah tidak membutuhkan akses istimewa atau interaksi yang mustahil? |

---

## 2. LAB NYATA — Tiga varian reflected XSS di aplikasi lab lokal

### Aplikasi lab

`lab-07/app.py` (dibangun di Ronde 1, Lesson 07) — toko lab di `http://127.0.0.1:18007`, endpoint `GET /search?q=...` merefleksikan `q` **tanpa escaping** ke dalam HTML (`<p>Hasil untuk: <b>{term}</b></p>`). Itu kerentanannya, dan sudah terbukti di ronde 1.

### Substitusi yang jujur

Tugas menyebut lab PortSwigger Practitioner XSS — itu butuh browser live, yang tidak tersedia bagi subagent ini. Substitusinya: **versi lokal dari pola yang sama** di aplikasi lab-07, yang merefleksikan input persis seperti lab PortSwigger. Yang dibuktikan di sini adalah sisi server (refleksi utuh ke halaman korban) dengan `curl` sebagai "korban" segar (tanpa cookie, permintaan terpisah). Batas bukti: eksekusi JavaScript tidak dijalankan di browser nyata dalam sesi ini — yang dibuktikan adalah payload `<script>` utuh sampai ke HTML halaman korban, dan browser yang membuka URL itu akan mem-parse/mengeksekusi tag `<script>` tersebut di origin korban. Itu adalah bukti sisi-server yang sah untuk triase; klaim eksekusi di browser tidak dibuat seolah sudah ada screenshot browser.

### Bukti lab (dijalankan 2026-11-22)

Server lab dijalankan lokal, lalu tiga permintaan "korban" diuji:

**Varian 1 — URL berbahaya, korban segar membuka tautan:**
```
GET /search?q=%3Cscript%3Ealert(document.domain)%3C%2Fscript%3E
→ <p>Hasil untuk: <b><script>alert(document.domain)</script></b></p>
```
Payload terefleksi **verbatim, 3/3 pengulangan** (masing-masing `grep -c` = 1). Permintaan dilakukan tanpa cookie dan tanpa riwayat penyerang — ini simulasi korban lain yang membuka URL yang dikirim penyerang.

**Varian 3 — payload hanya ubah judul tab, korban segar:**
```
GET /search?q=%3Cscript%3Edocument.title%3D%27pwned%27%3C%2Fscript%3E
→ <p>Hasil untuk: <b><script>document.title='pwned'</script></b></p>
```
Juga terefleksi verbatim — refleksinya nyata, tetapi dampaknya yang dinilai di bawah.

**Varian 2 — kontrol korban (halaman normal, tanpa payload):**
```
GET /search?q=jaket → (tidak ada <script> di halaman korban — bersih)
```
Dan untuk varian 2 sendiri: tidak ada permintaan HTTP yang membawa payload ke korban — payload hanya ditempel penyerang di konsol DevTools browsernya sendiri, jadi tidak ada respons server yang bisa ditunjukkan sebagai bukti serangan ke korban. Itulah poinnya (lihat tabel).

---

## 3. Gerbang 7 Pertanyaan — tiga varian, tiga tabel

### Varian 1 — PoC kuat: URL berbahaya, korban lain mengklik dan payload tereksekusi di sesinya

Penyerang mengirim tautan `http://127.0.0.1:18007/search?q=<script>alert(document.domain)</script>` (URL-encoded); korban mengklik; payload tereksekusi di origin lab dalam sesi korban.

| # | Pertanyaan | Hasil | Alasan (satu kalimat) |
|---|---|---|---|
| Q1 | Dapat direproduksi konsisten? | **Lolos** | Payload terefleksi verbatim dalam 3/3 permintaan korban segar tanpa cookie. |
| Q2 | Dampak nyata di luar akun sendiri? | **Lolos** | JavaScript tereksekusi di origin dan sesi korban lain, bukan di akun penyerang sendiri. |
| Q3 | Eksploitasi oleh penyerang nyata realistis? | **Lolos** | Penyerang cukup mengirim tautan dan korban cukup mengklik — rantai serangan standar reflected XSS. |
| Q4 | In-scope dan bukan perilaku yang dimaksud? | **Lolos** | Endpoint `/search` adalah aplikasi lab sendiri (in-scope latihan) dan refleksi tanpa escaping adalah kerentanan, bukan fitur. |
| Q5 | Bukan duplikat / sudah diketahui? | **Lolos** | Temuan lokal baru ini belum pernah dilaporkan ke program mana pun. |
| Q6 | Ada bukti PoC yang jelas? | **Lolos** | URL persis + respons korban yang berisi `<script>alert(document.domain)</script>` utuh adalah PoC yang dapat diulang. |
| Q7 | Tidak butuh akses istimewa / interaksi mustahil? | **Lolos** | Tanpa login, tanpa admin, korban hanya perlu mengklik satu tautan. |

**Verdict: LOLOS 7/7 → boleh dibuatkan laporan.** Satu-satunya varian yang lolos.

### Varian 2 — Self-XSS: payload hanya berjalan di browser penyerang sendiri

Penyerang menempelkan `alert(document.domain)` (atau kode JS apa pun) ke konsol DevTools browsernya sendiri — atau menempelkan payload ke kotak pencariannya sendiri — dan kode itu berjalan di sesinya sendiri. Tidak ada tautan yang bisa dikirim ke korban: korban yang membuka tautan lab mana pun mendapat halaman bersih (lihat kontrol korban di atas), dan satu-satunya cara korban "terkena" adalah bila korban sendiri yang menempelkan kode itu ke konsolnya.

| # | Pertanyaan | Hasil | Alasan (satu kalimat) |
|---|---|---|---|
| Q1 | Dapat direproduksi konsisten? | **Lolos** | Menempel kode ke konsol sendiri selalu mengeksekusi kode itu di browser sendiri. |
| Q2 | Dampak nyata di luar akun sendiri? | **Gagal** | Eksekusi hanya terjadi di sesi penyerang sendiri; tidak ada data atau sesi korban lain yang tersentuh. |
| Q3 | Eksploitasi oleh penyerang nyata realistis? | **Gagal** | Penyerang tidak punya cara memaksa korban menyerang dirinya sendiri; tidak ada jalur serangan ke korban. |
| Q4 | In-scope dan bukan perilaku yang dimaksud? | **Gagal** | Menjalankan JS yang ditempel sendiri di konsol adalah perilaku browser yang memang dimaksud, bukan bug aplikasi. |
| Q5 | Bukan duplikat / sudah diketahui? | **Lolos** | Bukan duplikat laporan — tetapi ini tidak menyelamatkannya karena Q2–Q4 sudah gagal. |
| Q6 | Ada bukti PoC yang jelas? | **Gagal** | Yang bisa ditunjukkan hanya eksekusi di browser sendiri, bukan bukti serangan terhadap korban lain. |
| Q7 | Tidak butuh akses istimewa / interaksi mustahil? | **Gagal** | Membutuhkan korban secara sukarela menempelkan kode asing ke konsolnya — interaksi yang tidak bisa dipaksakan penyerang. |

**Verdict: DIBUNUH — gagal di Q2, Q3, Q4, Q6, Q7.**

### Varian 3 — Langkah korban tidak realistis + dampak sangat kecil

Payload yang sama direfleksikan, tetapi isinya hanya `<script>document.title='pwned'</script>` (mengubah judul tab) dan tautannya dikirim sebagai **teks tercetak / pesan tanpa hyperlink**, sehingga korban harus menyalin manual URL panjang yang ter-encode lalu menempelkannya ke address bar — dan kalaupun berhasil, yang terjadi hanya judul tab berubah.

| # | Pertanyaan | Hasil | Alasan (satu kalimat) |
|---|---|---|---|
| Q1 | Dapat direproduksi konsisten? | **Gagal** | Rantai serangannya bergantung pada korban yang mau menyalin manual URL panjang, yang tidak terjadi andal dalam praktik. |
| Q2 | Dampak nyata di luar akun sendiri? | **Gagal** | Hanya mengubah judul tab korban; tidak ada data, sesi, atau aksi atas nama korban yang dicuri/dilakukan. |
| Q3 | Eksploitasi oleh penyerang nyata realistis? | **Gagal** | Penyerang tidak memperoleh apa pun dari eksekusi ini, jadi tidak ada motif maupun jalur eksploitasi yang masuk akal. |
| Q4 | In-scope dan bukan perilaku yang dimaksud? | **Lolos** | Endpoint lab in-scope dan refleksi tanpa escaping tetap bukan perilaku yang dimaksud. |
| Q5 | Bukan duplikat / sudah diketahui? | **Lolos** | Bukan duplikat laporan. |
| Q6 | Ada bukti PoC yang jelas? | **Lolos** | Respons korban berisi payload utuh — PoC membuktikan refleksi, tetapi hanya itu. |
| Q7 | Tidak butuh akses istimewa / interaksi mustahil? | **Gagal** | Membutuhkan korban menyalin manual URL panjang dari teks tercetak — interaksi yang tidak realistis. |

**Verdict: DIBUNUH — gagal di Q1, Q2, Q3, Q7.**

### Ringkasan triase

| Varian | Hasil | Gagal di |
|---|---|---|
| 1 — URL berbahaya, korban klik | **LOLOS 7/7 → laporkan** | — |
| 2 — Self-XSS (tempel di konsol sendiri) | **DIBUNUH** | Q2, Q3, Q4, Q6, Q7 |
| 3 — Ubah judul tab + salin manual | **DIBUNUH** | Q1, Q2, Q3, Q7 |

Pola yang terlihat: **refleksi yang sama persis bisa valid atau tidak valid** — yang membedakan bukan apakah payload tereksekusi, melainkan *di sesi siapa* ia tereksekusi, *bagaimana* penyerang menyampaikannya, dan *apa* yang bisa dilakukan penyerang setelahnya.

---

## 4. Draf laporan mini — hanya untuk Varian 1 (satu-satunya yang lolos)

### Judul

`GET /search?q=... merefleksikan input tanpa escaping sehingga penyerang dapat mengeksekusi JavaScript di sesi korban lain`

### Dampak

Reflected XSS pada endpoint pencarian lab lokal: penyerang yang mengirim tautan berbahaya kepada korban akan mengeksekusi JavaScript di origin aplikasi dalam sesi korban — jalur standar untuk pencurian sesi dan aksi atas nama korban pada aplikasi nyata. **Severity (konteks lab): Medium** — butuh interaksi korban (mengklik tautan), mengikuti pola Shopify #1147433 (UI:R → Medium, bukan Critical); di lab ini dampak dinyatakan konservatif karena aplikasi lab tidak punya autentikasi, cookie sesi, atau data sensitif yang bisa dicuri — angka dampak nyatanya adalah "eksekusi JS di sesi korban", bukan kebocoran data yang terukur.

### Langkah reproduksi persis

1. Setup: jalankan aplikasi lab lokal `python3 lab-07/app.py` (mendengarkan di `http://127.0.0.1:18007`).
2. Sebagai penyerang, susun URL: `http://127.0.0.1:18007/search?q=%3Cscript%3Ealert(document.domain)%3C%2Fscript%3E`.
3. Sebagai korban (browser/permintaan terpisah, tanpa cookie penyerang), buka URL itu.
4. Hasil: halaman korban menampilkan `Hasil untuk: <b><script>alert(document.domain)</script></b>` dan browser mengeksekusi `alert(document.domain)` di origin lab.
5. Ulangi langkah 3 tiga kali — hasil sama setiap kali (3/3).

### Bukti

- Respons HTTP korban (segar, tanpa cookie): `<!doctype html>...<p>Hasil untuk: <b><script>alert(document.domain)</script></b></p><ul><li>(tidak ada hasil)</li></ul>...` — payload utuh, tanpa escaping.
- Kontrol: `GET /search?q=jaket` mengembalikan halaman tanpa `<script>` — refleksi hanya terjadi pada input yang mengandung payload.
- Akar masalah: `lab-07/app.py`, handler `/search` — `term` disisipkan langsung ke HTML tanpa `html.escape` (modul `html` sudah diimpor di file itu tetapi sengaja tidak dipakai — bukti perbandingan: pengaman tersedia di file yang sama, tetapi tidak dipakai di jalur ini).
- Perbaikan yang diusulkan: escape `term` dengan `html.escape()` sebelum refleksi (atau, lebih baik, jangan pernah merefleksikan input mentah ke HTML).

---

## 5. Catatan kill — dua varian yang dibunuh

**Varian 2 (self-XSS) — DIBUNUH.** Gagal di Q2 (dampak), Q3 (eksploitasi nyata), Q4 (perilaku yang memang dimaksud), Q6 (PoC), dan Q7 (interaksi mustahil): tidak ada korban lain yang tersentuh karena eksekusi hanya terjadi di browser penyerang sendiri.
Agar layak dilaporkan, temuan ini harus berubah menjadi vektor yang bisa disampaikan penyerang — misalnya payload yang terefleksi lewat URL dan tereksekusi saat korban lain membuka tautan, tanpa korban harus menempelkan apa pun sendiri (itulah Varian 1).

**Varian 3 (ubah judul + salin manual) — DIBUNUH.** Gagal di Q1 (langkah korban tidak realistis), Q2 (dampak), Q3 (eksploitasi nyata), dan Q7 (interaksi mustahil): refleksinya nyata, tetapi yang diubah hanya judul tab dan korban harus menyalin manual URL panjang.
Agar layak dilaporkan, dua hal harus berubah: payload harus memberi dampak nyata ke korban (membaca sesi atau melakukan aksi atas namanya, bukan kosmetik), dan penyampaiannya harus menjadi tautan yang cukup diklik, bukan teks yang harus disalin manual.

---

## 6. Kuis Space

**Pertanyaan:** Reflected XSS yang hanya aktif bila kamu sendiri menempel URL berbahaya ke address bar, tidak tersimpan di server, tidak bisa mencuri data/sesi orang lain tanpa korban melakukan langkah yang sama secara manual. Keputusan triase paling tepat?

**Jawaban benar: opsi 1 — bunuh temuan ini sebelum menulis laporan, karena gagal di pertanyaan dampak dan eksploitasi nyata — ini self-XSS yang tidak berdampak ke korban lain.**

**Verifikasi:** Ini adalah Varian 2 di lab di atas, yang dibunuh gerbang dengan bukti: (a) Q2 Gagal — eksekusi hanya di sesi sendiri, tidak ada data/sesi korban lain yang tersentuh; (b) Q3 Gagal — penyerang nyata tidak punya jalur untuk mengeksploitasi korban lain, karena korban harus menyerang dirinya sendiri secara manual; (c) kontrol korban bersih — tautan lab normal tidak mengandung payload apa pun. Temuan ini gagal di gerbang sebelum satu kata laporan ditulis, persis seperti aturan emas ronde 1 ("ONE wrong answer = STOP").

---

## 7. Jurnal

### Konsep

Ronde 1 mengajarkan gerbang sebagai teori + penilaian retrospektif atas laporan orang lain; ronde 2 membuktikan bahwa **gerbang yang sama, diterapkan pada kode yang sama, memberi verdict berbeda tergantung sudut triase** — refleksi XSS yang identik bisa lolos 7/7 sebagai laporan Medium atau dibunuh di lima pertanyaan sebagai self-XSS. Triase bukan tentang "apakah bug-nya nyata" (ketiga varian memakai refleksi yang sama-sama nyata), melainkan tentang "apakah penyerang nyata bisa menyakiti korban nyata dengan ini, dan apakah program akan membayar dampak itu".

### Prasyarat (untuk bisa memakai gerbang ini)

1. Punya PoC yang bisa diulang dari sisi korban, bukan hanya dari sisi penyerang (Varian 1 vs Varian 2 dibedakan oleh ini).
2. Jujur soal prasyarat: interaksi korban apa yang dibutuhkan, dan apakah interaksi itu realistis (klik tautan = ya; tempel kode ke konsol = tidak).
3. Pisahkan bukti teknis (refleksi terjadi) dari klaim dampak (apa yang bisa dilakukan penyerang setelahnya) — Varian 3 menunjukkan keduanya bisa berbeda arah.

### Dampak realistis

- Untuk hunter: membunuh Varian 2 dan 3 di menit ke-5 menghemat laporan yang pasti ditolak dan melindungi rasio validitas; hanya Varian 1 yang layak menghabiskan waktu menulis.
- Untuk kredibilitas: mengajukan self-XSS sebagai temuan adalah sinyal ke triager bahwa pelapor tidak membedakan "kode berjalan" dari "korban dirugikan" — kesalahan yang merusak kepercayaan lebih dari sekadar satu penolakan.
- Batas jujur: laporan mini Varian 1 ditulis Medium secara konservatif karena lab ini tidak punya sesi/data nyata untuk dicuri; pada aplikasi nyata dengan sesi, pola yang sama biasanya dinilai lebih tinggi — severity akhir tetap wewenang program.

---

## Refleksi

Perbedaan paling besar antara putaran Apprentice sebelumnya dan keputusan triase di level Practitioner ini: di Apprentice pertanyaannya adalah "apakah bug-nya nyata dan bisa dibuktikan", sedangkan di Practitioner pertanyaannya adalah "apakah penyerang nyata bisa menyakiti korban nyata dengan bug ini tanpa korban menyerang dirinya sendiri — dan kalau tidak, temuan itu dibunuh sebelum satu kata laporan ditulis".

---

## Sumber

1. `~/workspace/brio-belajar/bounty-security/2026-11-22/lesson-08-triage-ronde-1.md` — Gerbang 7 Pertanyaan + 3 disclosure HackerOne (IBM #4152726, Starbucks #531051, Shopify #1147433)
2. `~/workspace/custom-skills/web3-bug-bounty-hunting/reference/05-triage-report.md` — "THE 7-QUESTION GATE", severity matrix, template laporan (dibaca sebagai markdown; tidak ada script dijalankan)
3. `~/workspace/brio-belajar/bounty-security/2026-11-22/lab-07/app.py` — aplikasi lab lokal (milik sendiri, `127.0.0.1:18007`), endpoint `/search` merefleksikan `q` tanpa escaping

## Catatan substitusi / batas bukti

- Lab PortSwigger Practitioner XSS butuh browser live yang tidak tersedia bagi subagent ini; diganti dengan versi lokal dari pola yang sama di aplikasi lab-07 ronde 1, yang terbukti merefleksikan input — substitusi dinyatakan jujur, bukan disamarkan.
- Bukti eksekusi: yang dibuktikan dengan `curl` adalah payload `<script>` utuh sampai ke HTML halaman "korban" segar (3/3 pengulangan); eksekusi JavaScript di browser nyata tidak dijalankan/diklaim dengan screenshot dalam sesi ini — eksekusi mengikuti parsing `<script>` standar oleh browser yang membuka URL korban.
- Tidak ada scan/test terhadap target apa pun; tidak ada tool khusus yang dipakai; semua pengujian terhadap `127.0.0.1` milik sendiri.
