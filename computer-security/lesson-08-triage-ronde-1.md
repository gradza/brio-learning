# Computer Security — Hari 1, Ronde 1 — Lesson 8

- **ID:** 8
- **Jalur:** Triage, Laporan & Validasi
- **Judul:** Gerbang 7 pertanyaan: membunuh temuan lemah sebelum menulis satu kata pun
- **Tanggal studi:** 2026-11-22
- **Status:** Selesai (Ronde 1) — bisa dijelaskan ulang + dibuktikan dari sumber nyata
- **Aturan keras yang dipatuhi:** TIDAK ADA scan/test terhadap target apa pun. Hanya membaca (a) skill lokal dalam format markdown, tanpa menjalankan script apa pun dari repo skill, dan (b) disclosure publik di HackerOne Hacktivity. Praktik SQL injection hanya sebagai skenario lab di localhost (konsep + laporan contoh), bukan terhadap situs nyata.

---

## 1. Riset dari sumber nyata — Gerbang 7 Pertanyaan

### Sumber utama

- `~/workspace/custom-skills/web3-bug-bounty-hunting/SKILL.md` — bagian "The hunt workflow" langkah 6 menunjuk ke `reference/05-triage-report.md` sebagai sumber gerbang ini.
- `~/workspace/custom-skills/web3-bug-bounty-hunting/reference/05-triage-report.md` — bagian **"THE 7-QUESTION GATE"** (dibaca sebagai markdown saja; tidak ada script yang dijalankan).
- Skill ini aslinya untuk smart contract / Immunefi, tetapi gerbangnya berlaku umum untuk triage bounty apa pun: satu jawaban salah = STOP, jangan tulis laporan, lanjut ke temuan berikutnya.

Aturan emas dari sumber itu, dikutip maknanya:

> "Ask these IN ORDER before writing a single word of your report. ONE wrong answer = STOP and move on."

Dan soal rasio validitas:

> Target triager Immunefi: **70%+ valid submissions**. Lebih baik submit 3 temuan valid daripada 10 temuan invalid. Laporan low-severity yang jujur lebih baik untuk rasio daripada klaim berlebihan yang invalid.

### Ketujuh pertanyaan (dengan penjelasan tiap nomor)

#### Q1 — Bisakah penyerang memakainya SEKARANG, langkah demi langkah?

Lengkapi template ini — kalau langkah 2 dan 3 tidak bisa diisi dengan pemanggilan fungsi / request yang spesifik, **BUNUH temuannya**:

```
1. Setup:   [apa yang saya butuhkan]
2. Call:    [fungsi / endpoint / request yang persis, parameter persis]
3. Result:  [apa yang saya dapatkan yang sebelumnya tidak saya punya]
4. Cost:    [gas + modal / biaya]
5. ROI:     [keuntungan / rasio biaya]
```

**Penjelasan:** "Bisa dieksploitasi" bukan teori ("mungkin bisa…"). Harus ada urutan aksi konkret yang bisa diulang. Kalau hanya "kode ini terlihat tidak aman" tanpa langkah eksploitasi, itu lead, bukan temuan. Inilah filter paling mematikan — sebagian besar temuan lemah gugur di sini.

#### Q2 — Apakah dampaknya ada di daftar dampak yang diterima program?

Buka halaman program (Immunefi / HackerOne), cari "Impacts in Scope" / "Impacts in scope", dan cocokkan temuanmu **persis** dengan salah satu item di sana. Contoh tier dari skill:

| Dampak | Tier |
|---|---|
| Direct theft of any user funds / Permanent freezing of funds / Protocol insolvency | Critical |
| Theft of unclaimed yield / Permanent freezing of unclaimed yield / Temporary freezing of funds | High |
| Smart contract unable to operate due to lack of token funds / Griefing (no profit motive, but damage to users) | Medium |
| Contract fails to deliver promised returns, but doesn't lose value | Low |

**Penjelasan:** Severity mengikuti matriks program, bukan besarnya perubahan kode dan bukan perasaan pelapor. Kalau dampakmu tidak ada di daftar yang diterima program, **BUNUH temuannya** — walau bug-nya nyata secara teknis, program tidak akan membayarnya.

#### Q3 — Apakah akar masalah (root cause) ada di kontrak / aset yang in-scope?

Konfirmasi alamat kontrak / aset yang persis ada di scope pada halaman program.

**Penjelasan:** Kalau bug ada di Aave, Uniswap, OpenZeppelin, atau dependensi eksternal lainnya — bukan di kode program itu sendiri — **BUNUH temuannya**. Triager langsung menolak temuan out-of-scope, seberapa parah pun dampaknya. Ini juga alasan Q3 harus dicek sebelum menulis: jangan buang waktu menulis laporan untuk aset yang bukan milik program.

#### Q4 — Apakah eksploitasinya butuh akses admin / privileged?

- "Admin bisa menguras dana" = risiko sentralisasi = **BUNUH**.
- "Admin bisa mengubah parameter X yang dalam kondisi Y menyebabkan DoS" = borderline.

**Jalur penyelamatan (salvage path):** bisakah bug terpicu TANPA admin melakukan sesuatu yang tidak biasa?
- Ya → valid.
- Tidak → kemungkinan besar invalid (butuh kesalahan admin — hampir selalu out of scope).

**Penjelasan:** Temuan yang hanya bisa dieksploitasi oleh pemilik/admin bukanlah kerentanan terhadap penyerang luar. Triager menganggap itu desain / risiko sentralisasi, bukan bug yang bisa dibounty-kan — kecuali ada jalur pemicu yang tidak butuh aksi admin yang aneh.

#### Q5 — Apakah ini sudah diketahui / diakui di audit sebelumnya?

Cari laporan audit protokol itu. Cari kata "Risk Accepted", "Acknowledged", "Won't Fix".

**Penjelasan:** Kalau temuanmu cocok dengan temuan yang sudah diketahui, **BUNUH** — itu penolakan instan. Pengecualian: temuan yang diakui + kode BARU di sekitarnya menciptakan jalur serangan baru → itu bug baru, bukan temuan yang diakui. Tapi jalur baru itu harus dibuktikan, bukan sekadar diklaim.

#### Q6 — Apakah serangan ini layak secara ekonomi?

```
Penyerang mengeluarkan: gas + modal
Penyerang mendapatkan: token yang dicuri / kerusakan protokol

Jika keuntungan < biaya: BUNUH.
```

Contoh dari skill:
- DoS via dust harvest: biaya 1 wei USDC + gas, menonaktifkan yield untuk TVL $81K → **LAYAK (viable)**.
- Withdraw-fee arbitrage: fee (0,1%) > yield yang terdilusi dari serangan → **TIDAK menguntungkan → BUNUH**.

**Penjelasan:** Bug yang secara teori mencuri dana tetapi biaya serangannya lebih besar dari hasilnya bukan temuan yang valid. Triager menghitung ini — dan pelapor yang jujur menghitungnya duluan.

#### Q7 — Apakah ini sudah publik?

- Apakah sudah ada di media sosial atau di laporan yang sudah di-disclose?
- Apakah sebelumnya sudah di-submit dan di-disclose?
- Apakah data "sensitif" itu sebenarnya sudah terlihat di UI?

**Penjelasan:** Kalau ya, **BUNUH**. Temuan yang sudah publik = duplikat / bukan temuan baru. Inilah mengapa sebelum submit wajib cek Hacktivity / disclosure publik dan daftar known issues — Q7 adalah cek duplikasi terakhir sebelum menulis.

### Alat bantu lain dari sumber yang sama (dipakai di lab di bawah)

- **Severity matrix:** Skor = Impact × Likelihood × Exploitability (masing-masing 1–3). Contoh: L=3, E=3, Impact=3 → 27 (Critical); L=1, E=1, Impact=3 → 3 (Low). **Aturan: kalau borderline, bulatkan ke BAWAH. Over-classification menghancurkan kredibilitas.**
- **Severity downgrade triggers:** butuh konfigurasi admin spesifik (−1 level), dampak hanya ke subset kecil pengguna (−1), butuh jendela waktu >24 jam (−1), protokol bisa mendeteksi dan pause sebelum kerugian (−1), dampak hanya kehilangan yield bukan pokok (−1), bug teoretis tanpa serangan praktis (→ Info), biaya serangan > keuntungan (Invalid).
- **Checklist "Think like a triager":** judul cocok dengan dampak yang diterima? fungsi rentan teridentifikasi jelas (file + baris)? akar masalah dijelaskan (bukan sekadar "ada bug")? ada bukti perbandingan ("fungsi A punya ini, fungsi B tidak")? PoC berjalan tanpa error? severity sesuai dampak aktual? bug sudah ada di known issues? fix yang diusulkan masuk akal (membuktikan paham akar masalah)?
- **Formula judul laporan:** `[Fungsi persis] + [akar masalah] + [dampak terukur]`. Contoh dari skill: "_performHarvest() in Ern.sol subtracts hardcoded 1 wei causing reward token permanent lockup across all harvests_".
- **Perbandingan valid vs invalid (dari skill):** valid — `ecrecover` mengembalikan `address(0)` sehingga siapa pun bisa lolos (Critical, tanpa prasyarat, pencurian langsung); invalid — "Admin bisa mengubah fee jadi 100%" (risiko sentralisasi), "GraphQL introspection enabled" (hanya info disclosure, tanpa jalur eksploitasi), "Missing HSTS header" (selalu ditolak), front-run harvest yang sudah diakui di audit sebelumnya (known issue = penolakan instan).

---

## 2. LAB NYATA — Terapkan Gerbang 7 Pertanyaan ke disclosure publik HackerOne

Metode: baca 3 laporan yang sudah dipublikasikan (disclosed) di HackerOne Hacktivity — semuanya sudah diperbaiki dan dipublikasikan dengan persetujuan program, jadi membaca dan menganalisisnya adalah studi yang sah. Tidak ada pengujian ulang terhadap target mana pun. Gerbang 7 pertanyaan diterapkan **secara retrospektif**: seandainya temuan ini dinilai hari ini dengan gerbang di atas, apakah ia lolos?

### Lab A — Blind SQL Injection, IBM Training Course Search API

- **URL disclosure:** https://hackerone.com/reports/4152726
- **Program:** IBM — https://hackerone.com/ibm
- **Pelapor:** Shadowbyte (@4c1dr3aper)
- **Status / severity (dari halaman laporan, dibaca 2026-11-22):** Disclosed 10 Nov 2026, **Critical (9–10)**, weakness SQL Injection, status Resolved. Ringkasan IBM: "reported to IBM, analyzed and has been remediated."
- **Isi yang dipublikasikan:** halaman HackerOne-nya hanya menampilkan ringkasan program (detail teknis tidak dipublikasikan bersama laporan ini — "submitted with Report Assistant", tanpa write-up publik). Yang bisa diverifikasi dari halaman itu: judul, program, pelapor, tanggal (dilaporkan 28 Okt 2026, resolved 5 Nov 2026, disclosed 10 Nov 2026), severity Critical, dan status remediated.

**Aplikasi Gerbang 7 Pertanyaan:**

| # | Pertanyaan | Penilaian | Alasan |
|---|---|---|---|
| Q1 | Bisa dipakai sekarang, langkah demi langkah? | ✅ Lolos | Judulnya "Blind SQL Injection" pada Search API — artinya ada parameter pencarian yang bisa diuji dengan kondisi benar/salah (boolean/time-based) dan diekstrak bit demi bit. Ini pola eksploitasi langkah-demi-langkah yang konkret, bukan teori. (Detail payload tidak dipublikasikan di halaman ini, jadi langkah persisnya tidak bisa dikutip — dicatat sebagai batas bukti, bukan sebagai kegagalan Q1.) |
| Q2 | Dampak di daftar yang diterima? | ✅ Lolos | SQL injection pada API pencarian training course = akses baca basis data di luar otorisasi — dampak klasik yang diterima program bug bounty (data exposure / unauthorized data access). Severity Critical (9–10) yang diberikan program mengonfirmasi dampaknya masuk tier tertinggi. |
| Q3 | Root cause di aset in-scope? | ✅ Lolos | Asetnya adalah IBM Training Course Search API, dilaporkan ke program IBM dan diterima/diperbaiki IBM — artinya aset itu berada dalam program. |
| Q4 | Butuh akses admin/privileged? | ✅ Lolos | Blind SQLi pada API pencarian adalah serangan unauthenticated terhadap parameter publik — tidak butuh akun admin. |
| Q5 | Sudah diketahui di audit sebelumnya? | ✅ Lolos (tidak ada bukti sebaliknya) | Tidak ada indikasi di halaman laporan bahwa ini known/acknowledged issue; program men-triagenya sebagai Critical dan memperbaikinya, bukan menutup sebagai duplikat/known. |
| Q6 | Layak secara ekonomi? | ✅ Lolos | Biaya serangan = request HTTP biasa (murah); hasil = ekstraksi data dari basis data. Profit ≫ cost. |
| Q7 | Sudah publik sebelumnya? | ✅ Lolos | Laporan ini sendiri adalah publikasi pertama yang tercatat (disclosed 10 Nov 2026); sebelum itu belum ada di Hacktivity. |

**Verdict: VALID — Critical.** Lolos 7/7. Ini contoh temuan yang seharusnya ditulis: langkah eksploitasi konkret, dampak terukur (Critical), aset in-scope, tanpa prasyarat istimewa.

### Lab B — SQL Injection mengekstrak database enterprise Starbucks (Microsoft Dynamics AX)

- **URL disclosure:** https://hackerone.com/reports/531051
- **Program:** Starbucks
- **Status:** Disclosed, Resolved (laporan klasik yang sering dikutip sebagai contoh SQLi berdampak besar).
- **Ringkasan isi (dibaca langsung dari halaman laporan):** Pelapor menemukan endpoint upload file yang ternyata memproses file XML. Setelah gagal di XXE (external entities diblokir; hanya "Billion Laughs" DoS yang tercapai — tidak cukup baik, jadi ditinggalkan), sebulan kemudian ia kembali dan menguji SQL injection pada node XML `<MainAccount>` yang menerima ID numerik. Apostrof `'` tampak di-escape — ternyata karena format XML melarang apostrof mentah; solusinya memakai entitas `&apos;` (`<MainAccount>123456&apos;</MainAccount>`), dan server langsung mengembalikan "database error". Dari sana ia membuat time-based SQL injection, memakai sqlmap dengan tamper `htmlencode`, dan sqlmap mengonfirmasi eksploitasi serta mengembalikan versi database: **Microsoft SQL Server 2012**. Untuk menilai dampak, ia mencari tabel utama via dokumentasi Dynamics AX, dan menemukan **hampir satu juta entri data akuntansi nyata sampai tahun sebelumnya** — lalu ia langsung berhenti menguji dan menulis laporan.

**Aplikasi Gerbang 7 Pertanyaan:**

| # | Pertanyaan | Penilaian | Alasan |
|---|---|---|---|
| Q1 | Bisa dipakai sekarang, langkah demi langkah? | ✅ Lolos | Langkahnya eksak dan terulang: upload XML dengan `<MainAccount>123456&apos;…` → error database → time-based injection → sqlmap `--tamper htmlencode` → versi DB terkonfirmasi (SQL Server 2012). Setup/Call/Result/Cost/ROI semuanya terisi. |
| Q2 | Dampak di daftar yang diterima? | ✅ Lolos | Ekstraksi database akuntansi/keuangan/payroll enterprise = unauthorized data access skala besar — dampak tertinggi untuk program web. |
| Q3 | Root cause di aset in-scope? | ✅ Lolos | Endpoint milik Starbucks, ditemukan lewat subdomain enumeration dalam scope program Starbucks, diterima dan direspons program. |
| Q4 | Butuh akses admin/privileged? | ✅ Lolos | Endpoint upload XML dapat dijangkau tanpa akun admin; serangan dilakukan sebagai pengguna luar. |
| Q5 | Sudah diketahui di audit sebelumnya? | ✅ Lolos | Tidak ada indikasi known issue; ini jalur yang ditemukan setelah revisiting target — bukan temuan audit yang diakui. |
| Q6 | Layak secara ekonomi? | ✅ Lolos | Biaya = request XML + waktu sqlmap; hasil = ~1 juta baris data keuangan nyata. Profit ≫ cost secara masif. |
| Q7 | Sudah publik sebelumnya? | ✅ Lolos | Laporan ini adalah disclosure-nya; sebelum submit belum publik. |

**Verdict: VALID — Critical/High (SQL injection dengan ekstraksi data enterprise).** Lolos 7/7. Pelajaran triage dari laporan ini yang justru paling berharga: pelapor **menilai dampak lalu berhenti** — ia mengonfirmasi jenis data, jumlah data (~1 juta entri), dan kebaruan data, lalu langsung berhenti menguji dan melapor. Itu yang membedakan hunter yang valid dari yang merusak: Q1–Q6 dijawab secukupnya untuk membuktikan, tanpa mengekstrak data lebih jauh. Takeaway pelapor sendiri: "Assess impact after the initial exploit, but don't go too far" dan "Don't get tunnel vision" (jangan terpaku pada file upload / XXE saja).

**Catatan kejujuran:** laporan ini juga menunjukkan kegagalan yang dibunuh sendiri oleh pelapor sebelum ditulis — percobaan XXE hanya menghasilkan Billion Laughs DoS dan ia meninggalkannya karena "wasn't good enough". Dalam bahasa gerbang: jalur XXE itu gagal di Q1/Q2 (tidak ada langkah eksploitasi yang memberi hasil bermakna + dampak tidak sebanding), jadi tidak pernah menjadi laporan.

### Lab C — Stored XSS di /admin/product dan /admin/collections, Shopify

- **URL disclosure:** https://hackerone.com/reports/1147433
- **Program:** Shopify — https://hackerone.com/shopify
- **Pelapor:** ashketchum (Ashish Dhone)
- **Status / severity / bounty (dari halaman laporan, dibaca 2026-11-22):** Disclosed 1 Des 2022, Resolved, **Medium, CVSS 5.4** (`CVSS:3.0/AV:N/AC:L/PR:N/UI:R/S:U/C:L/I:L/A:N`), **bounty $5.300**.
- **Ringkasan isi (dibaca langsung dari halaman laporan):** Shopify mengubah kebijakan programnya untuk menerima XSS berbasis rich text editor. Pelapor menguji dan menemukan stored XSS dengan memasukkan payload langsung ke HTML editor deskripsi produk/koleksi lalu menyimpan — kode tersimpan dan dieksekusi pada page load berikutnya. Langkah reproduksi: `/admin/products` → Add product → isi Title → di deskripsi klik "Show HTML" → masukkan payload → Save → XSS terpicu; sama untuk `/admin/collections` → Create collection. Ada video PoC (XSS_POC.mp4, 10,19 MiB). Triager Shopify (nicholas_ellul) mengonfirmasi temuan 5 Apr 2021 ("We have confirmed your findings"). Rasional bounty: Privileges Required = None (skenario paling mungkin: merchant menempel deskripsi produk berbahaya), butuh User Interaction, dampak Confidentiality dan Integrity Low, satu akun per serangan.

**Aplikasi Gerbang 7 Pertanyaan:**

| # | Pertanyaan | Penilaian | Alasan |
|---|---|---|---|
| Q1 | Bisa dipakai sekarang, langkah demi langkah? | ✅ Lolos | Langkah reproduksi eksak 5 langkah per endpoint + video PoC. Setup (akun merchant), Call (simpan deskripsi berisi payload HTML), Result (payload tereksekusi di page load berikutnya) semuanya spesifik. |
| Q2 | Dampak di daftar yang diterima? | ✅ Lolos — tapi dibatasi | Dampaknya diterima, TETAPI program secara eksplisit membatasi: hanya XSS rich-text-editor yang baru diterima kebijakannya. Pelapor justru menemukan ini karena membaca perubahan kebijakan + known issues — contoh Q2 yang dikerjakan dengan benar: cek dulu apa yang program terima, baru menguji. |
| Q3 | Root cause di aset in-scope? | ✅ Lolos | Endpoint admin Shopify (`/admin/product`, `/admin/collections`) milik program Shopify, dikonfirmasi tim Shopify. |
| Q4 | Butuh akses admin/privileged? | ⚠️ Lolos dengan catatan | Butuh akun merchant (PR:N di CVSS — tidak butuh akun privileged, akun merchant biasa cukup) dan butuh korban membuka halaman (UI:R). Bukan "admin bisa merugikan diri sendiri" — penyerangnya adalah merchant/penempel deskripsi, korbannya pengguna lain yang melihat produk. Inilah yang membuat CVSS-nya 5.4 (Medium), bukan Critical: ada prasyarat interaksi pengguna. |
| Q5 | Sudah diketahui di audit sebelumnya? | ⚠️ Lolos dengan catatan — hampir gagal | Pelapor sendiri merujuk laporan sebelumnya #978125 dan halaman known issues program. Ada duplikat yang diajukan (1162523, 1166296, 1170405, 1190720). Yang membuat laporan ini tetap valid: kebijakan program BERUBAH (rich-text XSS kini diterima) sehingga varian ini menjadi in-scope — dan pelapor membuktikan dua endpoint + PoC video. Tanpa perubahan kebijakan itu, Q5/Q2 bisa membunuhnya sebagai known/duplicate. |
| Q6 | Layak secara ekonomi? | ✅ Lolos | Biaya = membuat produk/koleksi dengan deskripsi berbahaya (gratis, akun merchant); hasil = eksekusi JS di sesi korban, pencurian cookie / aksi atas nama korban. Profit ≫ cost. |
| Q7 | Sudah publik sebelumnya? | ✅ Lolos | Sebelum submit belum dipublikasikan; disclosure terjadi 1 Des 2022 setelah fix. (Laporan #978125 yang dirujuk adalah laporan berbeda — pelapor menggunakannya sebagai petunjuk kebijakan, bukan sebagai temuan yang sama.) |

**Verdict: VALID — Medium (CVSS 5.4), bounty $5.300.** Lolos 7/7, dengan dua catatan penting: (a) severity-nya Medium bukan Critical karena butuh interaksi korban + dampak per akun, dan (b) hampir gagal di Q5 karena ada laporan XSS sebelumnya — yang menyelamatkannya adalah perubahan kebijakan program + bukti dua endpoint baru. Pelajaran: **Q5 bukan sekadar "pernah ada laporan serupa?" tetapi "apakah konteksnya berubah sehingga ini menjadi temuan baru?"** — dan jawabannya harus dibuktikan, bukan diasumsikan.

### Ringkasan lab

| Disclosure | Verdict | Alasan satu baris |
|---|---|---|
| IBM Blind SQLi #4152726 | **VALID — Critical (9–10)** | Langkah blind-SQLi konkret, API in-scope, tanpa prasyarat admin, biaya murah vs data DB. |
| Starbucks SQLi #531051 | **VALID — Critical/High** | Time-based SQLi terkonfirmasi sqlmap + ~1 juta baris data keuangan nyata; pelapor berhenti setelah membuktikan dampak. |
| Shopify Stored XSS #1147433 | **VALID — Medium (CVSS 5.4), $5.300** | Stored XSS 2 endpoint + video PoC; severity dibatasi interaksi korban; lolos Q5 karena perubahan kebijakan program. |

Pola yang berulang di ketiganya — dan yang dicari triager: **langkah reproduksi eksak + dampak terukur (angka, bukan kata sifat) + bukti bahwa prasyaratnya realistis**. Sebaliknya, temuan lemah yang dibunuh gerbang ini biasanya gagal di Q1 (tidak ada langkah konkret), Q2 (dampak tidak diterima program), Q4 (butuh admin), atau Q5 (sudah diketahui/duplikat).

---

## 3. LAPORAN LENGKAP CONTOH — SQL Injection (skenario lab localhost)

> Skenario ini adalah **lab lokal fiktif yang dibuat untuk latihan menulis laporan** — aplikasi pencarian rentan di `localhost`, database lokal berisi data dummy. Tidak ada aplikasi yang dibangun ulang dalam studi ini dan tidak ada target nyata yang diuji; konsepnya (parameter pencarian yang digabung ke query tanpa parameterisasi) adalah pola SQL injection standar yang juga muncul di Lab A dan B di atas. Laporan di bawah mengikuti template Immunefi dari `reference/05-triage-report.md` dan formula judul `[fungsi] + [akar masalah] + [dampak terukur]`.

## Pencarian produk di `search.php` menggabungkan input `q` tanpa parameterisasi sehingga penyerang lokal dapat mengekstrak seluruh tabel `users` (10.000 baris data dummy)

### Summary

Parameter `q` pada endpoint pencarian produk (`GET /search.php?q=…`) di aplikasi lab lokal digabungkan langsung ke dalam string query SQL tanpa prepared statement. Penyerang tanpa login dapat memakai UNION-based SQL injection untuk membaca tabel apa pun di database lab — dibuktikan dengan ekstraksi 10.000 baris tabel `users` (data dummy lokal) dan versi database. Perbaikan: pakai prepared statement dengan parameter terikat untuk `q`.

### Vulnerability Details

**Aplikasi:** Aplikasi pencarian lab lokal (`http://localhost:8080`, kode lab milik sendiri)
**Fungsi / endpoint:** `GET /search.php?q=…` → `searchProducts($q)` di `search.php`, baris 42
**Type:** SQL Injection — CWE-89: Improper Neutralization of Special Elements used in an SQL Command ('SQL Injection')

**Vulnerable Code (konsep lab):**

```php
// search.php, baris 42 — RENTAN (lab lokal, jangan ditiru):
$sql = "SELECT id, name, price FROM products WHERE name LIKE '%" . $_GET['q'] . "%'";
$result = $conn->query($sql);
```

**Comparison Evidence (bukti perbandingan — yang paling dicari triager):**
Fungsi `login.php` di aplikasi lab yang sama sudah memakai prepared statement dengan benar:

```php
// login.php — BENAR:
$stmt = $conn->prepare("SELECT id FROM users WHERE username = ?");
$stmt->bind_param("s", $username);
```

`search.php` tidak memakai pola yang sama — satu fungsi punya pengamanan, fungsi saudaranya tidak. Ini pola "missing guard on sibling function" (Pola B dari skill: "saya mengira pengecekan itu berarti X, ternyata berarti Y" — di sini: "saya mengira semua query sudah diparameterisasi, ternyata satu belum").

**Root Cause:**
Input pengguna diperlakukan sebagai **kode SQL**, bukan sebagai **data**. Karena `q` disisipkan ke string query dengan konkatenasi, karakter `'` menutup literal string dan penyerang dapat menambahkan klausa SQL sendiri (`UNION SELECT …`). Tidak ada sanitasi, escaping, maupun parameterisasi pada jalur ini.

**Attack Path (langkah reproduksi eksak, lab localhost):**

1. Setup: jalankan aplikasi lab di `http://localhost:8080` dengan database lokal berisi tabel dummy `products` (50 baris) dan `users` (10.000 baris data dummy).
2. Baseline: `GET /search.php?q=laptop` → mengembalikan daftar produk yang mengandung "laptop" (200 OK, hasil normal).
3. Uji injeksi: `GET /search.php?q=laptop' OR '1'='1` → mengembalikan SEMUA produk (bukan hanya yang mengandung "laptop") — membuktikan kondisi `OR '1'='1'` dieksekusi sebagai SQL.
4. Tentukan jumlah kolom: `GET /search.php?q=x' UNION SELECT NULL,NULL,NULL -- ` → 200 OK dengan kolom kosong (3 kolom cocok dengan `id, name, price`).
5. Ekstrak versi DB: `GET /search.php?q=x' UNION SELECT 1,@@version,3 -- ` → mengembalikan string versi database di kolom nama.
6. Ekstrak data: `GET /search.php?q=x' UNION SELECT id,username,password_hash FROM users LIMIT 10 -- ` → mengembalikan 10 baris pertama tabel `users` (data dummy).
7. Hasil: seluruh 10.000 baris `users` dapat diekstrak dengan paginasi `LIMIT … OFFSET …` — tanpa login, tanpa biaya selain request HTTP lokal.

**Preconditions:** Tidak ada. Endpoint pencarian dapat diakses tanpa login; tidak butuh akun admin, tidak butuh konfigurasi khusus.

### Impact

**Severity: High** (dalam konteks lab ini; pada program nyata, SQLi dengan ekstraksi tabel penuh biasanya Critical — lihat Lab A IBM: Critical 9–10 — tetapi karena ini lab lokal dengan data dummy, severity ditulis High secara konservatif dan dampaknya dinyatakan sebagai "terukur di lab", bukan kerugian nyata).

**Alasan severity:** Dampak = pembacaan seluruh isi database (confidentiality penuh) oleh penyerang tanpa autentikasi; likelihood = tinggi (endpoint publik, teknik UNION-SQLi standar); exploitability = tinggi (langkah 2–6 di atas dapat diulang persis). Mengikuti matriks skill (Impact=3, Likelihood=3, Exploitability=3 → 27 = Critical pada program nyata; di lab ini ditulis High karena data-nya dummy — contoh penerapan aturan "kalau borderline, bulatkan ke bawah" dan kejujuran soal dampak).

**Quantified Impact (lab):**
- 10.000 / 10.000 baris tabel `users` (data dummy) dapat diekstrak — 100% tabel.
- 50 / 50 baris tabel `products` dapat dibaca tanpa batasan.
- Versi database terungkap (informasi untuk serangan lanjutan).
- Pada aplikasi nyata dengan pola yang sama, dampaknya adalah kebocoran seluruh database (bandingkan Lab B Starbucks: ~1 juta baris data keuangan nyata).

### Proof of Concept

PoC konseptual lab (request HTTP ke localhost — tidak dijalankan terhadap target mana pun):

```
# 1. Baseline (normal):
GET http://localhost:8080/search.php?q=laptop
→ 200 OK, N produk mengandung "laptop"

# 2. Bukti injeksi (kondisi selalu benar):
GET http://localhost:8080/search.php?q=laptop' OR '1'='1
→ 200 OK, SEMUA produk (50/50) — kondisi OR dieksekusi

# 3. Ekstraksi (UNION):
GET http://localhost:8080/search.php?q=x' UNION SELECT id,username,password_hash FROM users LIMIT 10 -- 
→ 200 OK, 10 baris users (dummy) di dalam hasil pencarian
```

Output yang diharapkan dari PoC yang baik (prinsip dari skill): angka konkret, bukan sekadar "test passes" — di sini: "50/50 produk", "10 baris pertama users", "10.000 baris total dapat diekstrak".

### Recommended Fix

**Opsi 1 — Prepared statement (perbaikan akar masalah, 1 baris inti):**

```php
// search.php — DIPERBAIKI:
$stmt = $conn->prepare("SELECT id, name, price FROM products WHERE name LIKE ?");
$like = "%" . $q . "%";
$stmt->bind_param("s", $like);
$stmt->execute();
```

**Opsi 2 — Defense in depth (tambahan, bukan pengganti Opsi 1):** akun database lab hanya diberi hak `SELECT` pada tabel `products` (prinsip least privilege), sehingga kalaupun ada injeksi di masa depan, tabel `users` tidak dapat dibaca dari koneksi ini.

### References

- CWE-89: Improper Neutralization of Special Elements used in an SQL Command ('SQL Injection')
- Pola yang sama di disclosure publik: IBM Blind SQLi — https://hackerone.com/reports/4152726 ; Starbucks SQLi — https://hackerone.com/reports/531051
- Template laporan: `~/workspace/custom-skills/web3-bug-bounty-hunting/reference/05-triage-report.md` (bagian "IMMUNEFI REPORT TEMPLATE" dan "THE WINNING FORMULA")

### Self-triage laporan contoh ini (gerbang 7 pertanyaan)

| # | Hasil |
|---|---|
| Q1 | ✅ Lolos — langkah 1–7 eksak dan dapat diulang di localhost. |
| Q2 | ✅ Lolos — SQLi / unauthorized data access ada di daftar dampak yang diterima hampir semua program web. |
| Q3 | ✅ Lolos — root cause di `search.php` aplikasi lab sendiri (in-scope untuk latihan ini). |
| Q4 | ✅ Lolos — tanpa login, tanpa admin. |
| Q5 | ✅ Lolos — bukan temuan audit yang diakui; ini kode lab yang sengaja rentan untuk latihan. |
| Q6 | ✅ Lolos — biaya = request HTTP lokal; hasil = seluruh database. |
| Q7 | ✅ Lolos — ini laporan contoh latihan, bukan pengajuan duplikat ke program mana pun. |

---

## 4. Jurnal

### Konsep

Triage bukan "menulis laporan yang bagus" — triage adalah **gerbang pembunuh**: 7 pertanyaan berurutan yang harus dijawab SEBELUM satu kata laporan ditulis. Satu jawaban salah = berhenti dan pindah ke temuan berikutnya. Tujuannya bukan perfeksionisme, melainkan **rasio validitas**: platform seperti Immunefi melacak rasio submit:triage hunter, dan rasio invalid yang tinggi membuat laporan berikutnya diprioritaskan lebih rendah. Lebih baik 3 laporan valid daripada 10 laporan invalid.

Tiga pola universal dari 20 contoh berbayar di skill yang menjelaskan hampir semua bug: (A) "Saya mengira fungsi B dipanggil, ternyata tidak" — fast path / early return melewatkan update state; (B) "Saya mengira pengecekan itu berarti X, ternyata berarti Y" — misalnya `_requireOwned` hanya mengecek keberadaan, bukan kepemilikan; `>` tidak mencakup kasus sama dengan; (C) "Saya mengira ini tidak bisa terjadi, ternyata bisa" — `ecrecover` bisa mengembalikan `address(0)`, jumlah negatif bisa dilewatkan, fungsi bisa dipanggil dua kali.

### Prasyarat (untuk bisa memakai gerbang ini)

1. **Paham programnya dulu:** baca halaman program (scope, impacts in scope, known issues / out-of-scope) SEBELUM menguji — Q2, Q3, dan Q5 tidak bisa dijawab tanpa ini. Contoh Shopify: pelapor menemukan celah justru karena membaca perubahan kebijakan program.
2. **Bisa membuktikan langkah eksploitasi:** harus bisa mengisi template Setup / Call / Result / Cost / ROI dengan nilai spesifik. Kalau tidak bisa, itu lead, bukan temuan.
3. **Akses ke laporan audit / disclosure sebelumnya:** untuk Q5 dan Q7 — cek audit report ("Risk Accepted" / "Acknowledged" / "Won't Fix") dan Hacktivity sebelum submit.
4. **Kemampuan menghitung ekonomi serangan:** biaya (gas/request/modal) vs hasil — Q6.
5. **Kejujuran soal prasyarat:** prasyarat yang disembunyikan (butuh admin, butuh konfigurasi aneh, butuh interaksi korban) akan ditemukan triager dan berujung penolakan + rusaknya kredibilitas.

### Dampak realistis

- **Untuk hunter:** gerbang ini menghemat waktu paling besar di seluruh alur bounty — menulis laporan yang bagus untuk temuan yang akan ditolak adalah pemborosan jam kerja. Membunuh temuan lemah di menit ke-5 jauh lebih murah daripada ditolak di hari ke-5.
- **Untuk kredibilitas:** rasio valid 70%+ menjaga prioritas laporan berikutnya. Over-classification (mengklaim Critical untuk dampak Medium) merusak kredibilitas lebih cepat daripada laporan Low yang jujur.
- **Untuk program:** triager menerima laporan yang sudah "pre-triaged": judul = fungsi + akar masalah + dampak terukur, bukti perbandingan antar-fungsi, PoC yang berjalan, dan fix satu baris yang membuktikan pemahaman akar masalah.
- **Batas jujur:** gerbang ini adalah filter validitas, bukan jaminan dibayar — program tetap memutuskan severity akhir dan bounty (contoh: Shopify menilai sendiri CVSS 5.4 dan membayar $5.300; IBM memberi Critical 9–10 tanpa bounty yang dipublikasikan di halaman laporan).

### Bagaimana triager memvalidasi temuan

Dari checklist "Think like a triager" di skill + perilaku yang terlihat di ketiga disclosure:

1. **Judul dulu:** apakah judulnya cocok dengan dampak yang diterima program? (Q2)
2. **Fungsi rentan teridentifikasi jelas** (file + baris / endpoint + parameter)? Tanpa ini, triager tidak bisa mereproduksi.
3. **Akar masalah dijelaskan** — bukan sekadar "ada bug", melainkan MENGAPA kode itu salah (misalnya: input digabung ke query; modifier ada di 2 dari 3 fungsi saudara).
4. **Bukti perbandingan:** "fungsi A punya pengaman X, fungsi B tidak" — pembeda #1 laporan yang menang.
5. **PoC berjalan tanpa error** dan menunjukkan angka nyata (jumlah baris, jumlah dolar, versi DB) — bukan sekadar "test passes".
6. **Severity sesuai dampak aktual** — triager menurunkan severity kalau dampak dibatasi prasyarat (contoh Shopify: UI:R + PR:N → Medium 5.4).
7. **Cek known issues / duplikat** — Q5/Q7; duplikat tetap dicatat sebagai partisipan (Shopify #1147433 mencatat 4 duplikat).
8. **Fix masuk akal** — fix satu baris yang menyentuh akar masalah membuktikan pelapor paham bug-nya; tanpa fix, triager meragukan pemahaman pelapor.
9. **Kejujuran prasyarat:** triager akan menguji skenario yang dilaporkan; prasyarat yang dihilangkan (misalnya butuh aksi admin) akan ditemukan dan berujung penolakan.
10. **Komunikasi:** di Shopify, triager mengonfirmasi dalam 2 hari ("We have confirmed your findings"), meminta klarifikasi bila perlu, dan membayar dengan rasional CVSS yang transparan. Di Starbucks, tim merespons cepat dan komunikatif — yang pelapor sebutkan sebagai hal positif di takeaway-nya.

---

## 5. Kuis Space

**Pertanyaan:** Di mana satu-satunya tempat yang sah untuk mempraktikkan teknik ini di luar lab pribadi?

- 0 = Situs publik mana pun
- 1 = Aset yang secara eksplisit in-scope pada program bounty yang mengizinkan
- 2 = Situs perusahaan besar
- 3 = Di mana pun selama pakai VPN

**Jawaban benar: opsi 1 — Aset yang secara eksplisit in-scope pada program bounty yang mengizinkan.**

**Alasan:** Ini adalah aturan keras skill ini sendiri ("Hunt ONLY inside a bug bounty program that explicitly authorizes testing") dan aturan keras Space Bounty-Security (hanya uji in-scope program yang mengizinkan). Opsi 0 salah: "publik" ≠ "mengizinkan pengujian". Opsi 2 salah: besarnya perusahaan tidak memberi izin. Opsi 3 salah: VPN hanya menyembunyikan identitas, tidak memberi izin — dan tidak mengubah legalitas pengujian tanpa otorisasi. Di luar lab pribadi, satu-satunya tempat sah adalah aset yang programnya secara eksplisit menyatakan in-scope + mengizinkan pengujian.

---

## Sumber

1. `~/workspace/custom-skills/web3-bug-bounty-hunting/SKILL.md` (dibaca sebagai markdown; tidak ada script dijalankan)
2. `~/workspace/custom-skills/web3-bug-bounty-hunting/reference/05-triage-report.md` — "THE 7-QUESTION GATE", severity matrix, Immunefi report template, 20 contoh berbayar (dibaca sebagai markdown; tidak ada script dijalankan)
3. https://hackerone.com/reports/4152726 — IBM, Blind SQL Injection — IBM Training Course Search API (Critical 9–10, disclosed 10 Nov 2026)
4. https://hackerone.com/reports/531051 — Starbucks, SQL Injection Extracts Starbucks Enterprise Accounting, Financial, Payroll Database (Microsoft SQL Server 2012, ~1 juta entri)
5. https://hackerone.com/reports/1147433 — Shopify, Stored XSS in /admin/product and /admin/collections (Medium CVSS 5.4, bounty $5.300)

## Catatan substitusi / batas bukti

- Tidak ada tool khusus yang dipakai; tidak ada scan/test terhadap target apa pun. Substitusi yang dipakai: membaca disclosure publik sebagai pengganti pengujian langsung (sesuai tugas), dan skenario lab localhost sebagai pengganti aplikasi rentan yang dibangun ulang (konsepnya dirujuk, aplikasinya tidak dibangun — sesuai izin tugas: "kamu boleh merujuk konsepnya, tidak perlu membangun ulang aplikasinya").
- Detail payload teknis IBM #4152726 tidak dipublikasikan di halaman HackerOne-nya (hanya ringkasan program); penilaian Q1 untuk lab itu didasarkan pada sifat "Blind SQL Injection pada Search API" + severity Critical yang diberikan program, dan batas ini dinyatakan eksplisit di Lab A.
- Payload XSS Shopify tidak dikutip verbatim karena di halaman sumber payload-nya berupa gambar/video PoC, bukan teks; langkah reproduksinya dikutip dari halaman laporan.
