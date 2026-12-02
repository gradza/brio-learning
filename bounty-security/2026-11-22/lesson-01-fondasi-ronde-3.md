# Bounty-Security — Hari 1, Ronde 3 (Mahir) — Lesson 01

- **ID:** 1
- **Jalur:** Fondasi & Aturan Main
- **Topik:** Apa itu bug bounty: program, platform, dan cara kerjanya — ronde 3 (Mahir)
- **Tanggal studi:** 2026-11-22
- **Ronde:** 3 dari 3 (target: Mahir setelah 3 ronde dengan latihan/kuis baru)
- **Status:** Ronde 3 selesai — bisa membandingkan 3 program nyata dari 3 platform berbeda, menilai 2 laporan disclosed, membuktikan kelemahan auth BARU di lab lokal (tanpa login sama sekali), dan menulis laporan tiruan format platform
- **Aturan keras yang dipatuhi:** TIDAK ADA scan/test terhadap target apa pun. Semua lab di localhost / file lokal milik sendiri. Program nyata di latihan 1–2 hanya DIBACA halamannya (teks halaman via fetch/search), tidak diuji, tidak dikirimi request pengujian, tidak dibuat akun uji. Semua aset lab fiktif (`.local`).
- **Substitusi jujur:** PortSwigger Practitioner / Ethernaut butuh browser — subagent ini tidak punya browser, jadi latihan lab diganti versi LOKAL (`lab-01/auth-app/`, localhost saja). Bukan lab PortSwigger, dan file ini mengatakannya apa adanya. Catatan kejujuran tambahan ronde 3: fetch halaman utama Shopify di HackerOne (`hackerone.com/shopify`) **timeout dan tidak diulang** (sesuai aturan: tidak mengulang fetch yang gagal) — jadi detail program Shopify di bawah ini berasal dari cuplikan hasil pencarian (halaman `shopify-scripts` + statistik program + dua laporan disclosed yang berhasil dibaca penuh), bukan dari pembacaan penuh halaman policy utamanya; bagian yang tidak terverifikasi saya tandai. Fetch laporan #1699762 hanya menampilkan teks laporan (35 baris, tanpa timeline/bounty) — detail triase/bounty laporan itu saya ambil dari cuplikan hasil pencarian dan saya tandai sebagai demikian.

---

## 1. Pendalaman materi ronde 3 (di atas ronde 1–2)

Ronde 1 menjawab "apa itu bug bounty" dari empat platform. Ronde 2 mengajarkan membaca satu halaman program sampai habis. Ronde 3 naik ke **membandingkan program antar-platform dan menilai kualitas laporan orang lain** — dua keterampilan yang menentukan apakah seorang pemburu memilih target yang tepat dan menulis laporan yang dibayar, bukan sekadar menemukan bug.

1. **Program yang sama-sama "bug bounty" bisa sangat berbeda karakternya.** Shopify (HackerOne) adalah program Web2 raksasa dengan kompetisi duplikat yang ketat; Ultra Mobile (Bugcrowd) adalah program Web2 sempit dengan scope dua domain dan aturan main yang eksplisit; Chainlink (Immunefi) adalah program Web3 dengan hadiah jutaan dolar tapi menuntut PoC smart contract, KYC, dan larangan mainnet. Memilih program adalah memilih medan: pemula yang salah medan akan kalah oleh duplikat (Shopify) atau oleh syarat teknis (Chainlink) sebelum sempat belajar.
2. **Kualitas laporan terlihat dari apa yang bisa dilakukan triager TANPA bertanya.** Laporan #1147433 (Stored XSS, $5.300) dan #1699762 (Reflected XSS, $700) sama-sama tentang XSS di Shopify, tapi nasibnya berbeda jauh — yang satu dibayar $5.300 dengan rationale CVSS yang transparan, yang satu awalnya $0 + bonus $500 karena dampaknya dinilai tidak realistis (self-XSS di halaman tanpa konten terautentikasi). Pelajarannya: **dampak harus dibuktikan dengan skenario serangan yang realistis, bukan diklaim dengan kalimat generik.** "Bisa mencuri cookie" bukan dampak bila tidak ada cookie/sesi korban yang bisa dicuri di halaman itu.
3. **Auth yang rusak bisa lebih parah dari yang terlihat di ronde 2.** Ronde 2 membuktikan pengguna login bisa naik jadi admin dengan mengubah cookie `role`. Ronde 3 membuktikan **login itu sendiri tidak pernah diperiksa**: tanpa login apa pun, cukup menulis cookie `user=bob` atau `user=admin; role=admin` dan server percaya begitu saja. Akar masalahnya sama (server mempercayai klien), tapi prasyarat serangannya turun dari "butuh akun" menjadi "butuh nol akun" — dan severity-nya naik satu tingkat. Inilah mengapa laporan yang baik selalu menulis prasyarat serangan (unauthenticated vs authenticated) secara eksplisit: satu kata itu mengubah harga temuan.

---

## 2. Latihan 1 (10 menit) — Perbandingan 3 program nyata (pasif, hanya membaca)

**Yang dilakukan: HANYA membaca teks halaman** (fetch teks + cuplikan hasil pencarian). Tidak ada pengujian, tidak ada request ke aset program, tidak ada pembuatan akun.

| Aspek | 1. Shopify — HackerOne | 2. Ultra Mobile (Mint Mobile) — Bugcrowd | 3. Chainlink — Immunefi |
|---|---|---|---|
| **Aset in-scope** | Program utama: aset Shopify (detail daftar tidak terverifikasi di ronde 3 — fetch halaman utama timeout, lihat catatan di atas). Program `shopify-scripts`: isu MRuby apa pun yang bisa dieksploitasi lewat ESS (sandbox Shopify Scripts). | Sempit dan eksplisit — hanya 2 domain: `mintmobile.com` / `www.mintmobile.com` dan `ultramobile.com` / `www.ultramobile.com` (portal web pelanggan, WordPress + AWS + NextJS/React). | Luas, 24 aset: 14 web/app (`chain.link`, `cre.chain.link`, `data.chain.link`, `faucets.chain.link`, repo GitHub CCIP dkk.) + 10 smart contract (CCIP EVM/Solana, Chainlink EVM Contracts, Core Node, Solana programs, External Adapters, LibOCR). |
| **Aset out-of-scope** | Program `shopify-scripts`: tidak boleh menguji PoC di infrastruktur Shopify atau toko yang sudah ada. (Daftar out-of-scope program utama tidak terverifikasi di ronde 3.) | Semua domain/properti Ultra Mobile yang **tidak tercantum** = out-of-scope, termasuk semua subdomain yang tidak tercantum. Laporan atas aset milik Ultra yang out-of-scope tetap boleh dikirim, tapi **tidak eligible reward/poin**. | Daftar dampak out-of-scope panjang dan eksplisit (lihat 2.3). Aset yang tidak tercantum tetap bisa masuk lewat **Primacy of Impact** bila dampaknya in-scope (khas Immunefi). |
| **Kerentanan yang diberi reward** | `shopify-scripts`: RCE di luar sandbox seccomp-bpf ($20.000), bypass sandbox ($10.000), DoS infrastruktur ($5.000), isu keamanan MRuby di ESS ($1.000), bypass batas resource ($500), isu serialisasi/escaping ($200). Program utama memakai kalkulator CVSS (bukan tabel tetap) — contoh: Stored XSS CVSS 5.4 dibayar $5.300. | Fokus eksplisit: (1) informasi pelanggan Mint Mobile, (2) SIM swap pada akun target yang disediakan, (3) alur checkout kartu SIM, (4) kode promo diskon penuh. Bonus spotlight: sampai $9.000 untuk Critical + pengali 2x untuk P1–P3 (periode bonus). | **Impacts in Scope** didaftar per severity. Critical antara lain: manipulasi hasil voting governance, RNG yang bisa diprediksi/dimanipulasi, pelaporan harga/data yang salah, mengambil `/etc/shadow`/password DB/blockchain key dari server, injeksi kode yang berinteraksi jahat dengan wallet yang sudah terhubung, bypass RMN onchain curse, pencurian langsung dana pengguna, pembekuan dana permanen, insolvensi protokol, RCE. High antara lain: pelanggaran rate limit, injeksi HTML persisten, mengubah data sensitif pengguna lain. |
| **Kerentanan yang TIDAK diberi reward** | `shopify-scripts`: hanya isu keamanan yang diberi reward; bug tanpa implikasi keamanan jangan dilaporkan; hanya laporan orisinal yang dibayar (duplikat tidak). | Out-of-scope: aktivitas apa pun yang memengaruhi akun retailer/pelanggan di luar akun target yang disediakan; semua integrasi pihak ketiga; apa pun yang membuat layanan tidak bisa dipakai; pemrosesan pembayaran. | Best practice critiques; dampak teoretis tanpa bukti/demonstrasi; self-XSS; reflected plain-text injection; CSRF tanpa dampak state-modifying (mis. logout CSRF); missing security header/cookie flag tanpa demonstrasi dampak; laporan scanner otomatis tanpa dampak; hanya-DoS; phishing/social engineering; secret di GitHub tanpa bukti dipakai di produksi; dampak pada file test/konfigurasi; permintaan fitur. |
| **Kisaran reward** | `shopify-scripts`: $100–$20.000. Program utama: berbasis CVSS; total >$1.000.000 dibayarkan, 1.150+ kerentanan diselesaikan, bounty tertinggi $25.000 (angka dari halaman perayaan 5 tahun Shopify di HackerOne). | Tabel reward dasar **tidak terekspos di fetch halaman ini** — yang terlihat hanya bonus spotlight (sampai $9.000 untuk Critical, pengali 2x P1–P3). Saya tidak mengarang tabel dasarnya. | Smart Contract: Critical $100.000–$3.000.000 (10% dana yang langsung terdampak, maks $3.000.000), High s.d. $75.000, Medium s.d. $10.000, Low s.d. $5.000. Web/App: Critical s.d. $100.000, High s.d. $10.000, Medium s.d. $2.000, Low s.d. $1.000. (Angka reward dikutip dari ringkasan hasil pencarian yang merujuk halaman Immunefi — tab rewards tidak ikut ter-fetch di ronde 3.) Pembayaran USDC di Ethereum, denominasi USD. |
| **Aturan pengujian yang dilarang** | `shopify-scripts`: dilarang menguji PoC di infrastruktur Shopify / toko yang sudah ada. | Automated tooling **maks 5 requests/detik** (angka eksplisit — jarang sejelas ini). Akun: akun pribadi atau `@bugcrowdninja.com`; program unauthenticated (akun tidak disediakan — daftar sendiri). SIM/kartu/perangkat harus dibeli sendiri oleh peneliti. Dilarang: memengaruhi akun di luar target yang disediakan; membuat layanan tidak bisa dipakai. | **Dilarang keras testing di mainnet/public testnet** — PoC harus di local fork. Dilarang: phishing/social engineering ke karyawan/customer, DoS terhadap aset proyek, automated testing yang membanjiri traffic, publikasi sebelum patch. **PoC wajib** untuk semua laporan smart contract; laporan tanpa PoC tidak mendapat reward. |
| **Kebijakan safe harbor** | Tidak terverifikasi dari bacaan ronde 3 (fetch halaman utama timeout). Pola umum HackerOne dari ronde 1–2: safe harbor per program, bersyarat pada kepatuhan policy. | Tertulis eksplisit: riset sesuai policy dianggap **diotorisasi di bawah CFAA** (dan hukum negara bagian sejenis) dan **exempt dari DMCA** (tidak ada klaim atas pengelakan kontrol teknis); pembatasan Terms & Conditions yang mengganggu riset di-waive secara terbatas; riset dianggap lawful dan beritikad baik. Bila ragu: buat tiket ke Bugcrowd Support **sebelum** melanjutkan. | Safe Harbor Reward: TBD (di program contoh Immunefi, ronde 1). Aturan kerasnya justru di sisi lain: eksploitasi mainnet — walau niat melapor dan mengembalikan dana — diperlakukan sebagai pencurian. **KYC wajib sebelum payout**; negara yang dibatasi OFAC/resolusi UNSC tidak eligible. Disclosure butuh persetujuan tim Chainlink. |

**Tiga pola yang terlihat dari perbandingan ini:**

1. **Semakin besar hadiahnya, semakin keras syaratnya.** Chainlink membayar sampai $3 juta, tapi menuntut PoC smart contract + KYC + larangan mainnet + daftar dampak yang diterima (di luar daftar itu = out-of-scope walau asetnya in-scope). Shopify membayar berbasis CVSS dengan kompetisi duplikat yang tinggi. Ultra Mobile hadiahnya paling kecil, tapi aturannya paling mudah dibaca sampai habis oleh pemula.
2. **Cara tiap platform menulis "out-of-scope" berbeda.** Bugcrowd/Ultra menulisnya sebagai daftar aset + daftar aktivitas ("apa pun yang membuat layanan tidak bisa dipakai"). Immunefi/Chainlink menulisnya sebagai daftar **dampak** ("hanya dampak berikut yang diterima; semua dampak lain out-of-scope walau asetnya in-scope") — artinya di Immunefi, pertanyaan pertamanya bukan "aset apa?" melainkan "dampak apa?". HackerOne/Shopify-Scripts menulisnya sebagai daftar kategori + tabel hadiah per kategori.
3. **Angka yang eksplisit adalah hadiah bagi pembaca teliti.** Ultra Mobile menulis "maks 5 requests/detik" — angka itu adalah izin sekaligus batas: di bawah itu aman, di atas itu pelanggaran. Chainlink menulis "10% dana terdampak, min $100.000" — minimum itu sengaja dibuat agar peneliti tidak menahan laporan. Membaca angka-angka seperti ini adalah separuh pekerjaan sebelum menguji apa pun.

---

## 3. Latihan 2 (10 menit) — Menilai 2 laporan disclosed di HackerOne Hacktivity

**Yang dilakukan: HANYA membaca teks laporan yang sudah diungkap** (fetch teks). Tidak ada pengujian ulang, tidak ada kontak dengan program/peneliti.

### 3.1 Laporan A — Shopify, Report #1147433: "Stored XSS in /admin/product and /admin/collections"

- **Peneliti:** ashketchum (Ashish Dhone) · **Dilaporkan:** 3 Apr 2021 · **Severity:** Medium (CVSS 5.4) · **Bounty:** **$5.300** · **Status:** Resolved, disclosed 1 Des 2022 · **URL:** https://hackerone.com/reports/1147433
- **Isi singkat:** XSS tersimpan lewat editor HTML (Show HTML) di deskripsi produk dan koleksi di `/admin/product` dan `/admin/collections` — payload disimpan lalu dieksekusi saat halaman dimuat ulang. Peneliti merujuk perubahan policy program (Known issues: XSS berbasis rich text editor kini diterima) dan laporan terdahulu #978125 sebagai dasar bahwa area ini in-scope.

**3 hal yang membuat laporan ini mudah dipahami triager:**

1. **Judul + lokasi presisi.** Judul menyebut jenis (Stored XSS) dan kedua endpoint persis (`/admin/product`, `/admin/collections`) — triager langsung tahu apa dan di mana tanpa membaca isi.
2. **Langkah reproduksi bernomor, per endpoint, dengan bukti visual.** Langkah 1–5 ditulis terpisah untuk produk dan koleksi, disertai 3 screenshot (policy, produk, koleksi) + video PoC 10 MB. Triager bisa mengikuti tanpa menebak-nebak.
3. **Konteks policy dicantumkan.** Peneliti melampirkan screenshot policy dan merujuk Known issues — ia membuktikan sendiri bahwa area ini in-scope, jadi triager tidak perlu memverifikasi scope dari nol. Bonus: triage cepat (status Triaged 2 hari setelah submit, 5 Apr 2021) dan rationale bounty transparan (CVSS 5.4 dihitung terbuka: PR:N, UI:R, C:L/I:L).

**2 kekurangannya:**

1. **Payload tidak tertulis sebagai teks.** Payload hanya ada di dalam gambar/video ("Add below Payloads" — isi payloadnya tidak tercantum sebagai teks di laporan). Triager yang membaca teks saja tidak bisa menyalin payload; bila attachment rusak/kedaluwarsa, langkah reproduksi menjadi tidak lengkap. Pelajaran: selalu tulis payload sebagai teks (code block) di samping screenshot.
2. **Dampak ditulis generik + dua endpoint dalam satu laporan.** Bagian Impact hanya satu kalimat generik ("mencuri cookie, mengirim request atas nama korban") tanpa skenario serangan konkret: siapa korbannya (merchant lain? admin toko?), bagaimana korban dipancing membuka halaman itu. Selain itu dua endpoint digabung dalam satu laporan — berisiko dianggap dua temuan; buktinya, **4 laporan duplikat** diajukan setelahnya (#1162523, #1166296, #1170405, #1190720) dan perbaikan pertama sempat harus di-revert lalu diperbaiki ulang — disclosure baru terjadi 1 Des 2022, ~20 bulan setelah laporan.

### 3.2 Laporan B — Shopify, Report #1699762: "XSS in www.shopify.com/markets?utm_source="

- **Peneliti:** (nama tidak tercantum di fetch teks ronde 3) · **Dilaporkan:** 14 Sep 2022 · **Severity:** Low (CVSS 3.3 setelah koreksi) · **Bounty:** **$700** (setelah awalnya $0 + bonus $500) · **Status:** Resolved, disclosed 18 Okt 2022 · **URL:** https://hackerone.com/reports/1699762
- **Isi singkat:** Reflected XSS di `www.shopify.com/markets` lewat parameter `utm_source` — payload `injection%22%20style=%22animation-name:swoop-up%22%20onanimationstart=%22alert(document.domain)` memicu alert saat korban mengunjungi URL yang dibuat khusus. Serangan unauthenticated.
- **Catatan kejujuran:** fetch teks ronde 3 hanya menampilkan isi laporan peneliti (35 baris, tanpa timeline/bounty). Detail triase dan bounty di bawah ini berasal dari cuplikan hasil pencarian atas laporan yang sama: tim Shopify awalnya menilai ini self-XSS tanpa skenario serangan yang layak ("no direct Confidentiality, Integrity or Availability impact... no authenticated content on www.shopify.com"), memberi $0 + bonus $500, lalu mengoreksi menjadi $700 dengan CVSS 4.7 → 3.3 (Low).

**3 hal yang membuat laporan ini mudah dipahami triager:**

1. **Judul presisi sampai ke parameter.** Judul menyebut host, path, dan parameter (`utm_source`) — triager langsung tahu titik injeksinya.
2. **Payload lengkap sebagai teks yang bisa disalin + langkah reproduksi 1 langkah.** Satu URL lengkap dengan payload ter-encode; siapa pun bisa menempel URL itu dan melihat alert. Ini yang seharusnya dilakukan laporan A.
3. **Penjelasan cara kerja + rekomendasi perbaikan konkret.** Laporan menjelaskan singkat apa itu reflected XSS dan menyarankan perbaikan yang tepat (escape karakter `< > " '` sesuai konteks tempat string direfleksikan) — triager dan engineer langsung tahu apa yang harus diperbaiki.

**2 kekurangannya:**

1. **Dampak diklaim, bukan dibuktikan — dan klaimnya terlalu besar.** Bagian Impact menulis "attacker could steal user cookies, create a trusted phishing page or bypass any CSRF protection" tanpa satu pun bukti atau skenario: cookie apa yang bisa dicuri di `www.shopify.com` (halaman marketing tanpa konten terautentikasi)? CSRF apa yang di-bypass? Triage menilai tidak ada dampak CIA langsung — inilah yang membuat bounty awal $0. Pelajaran ronde 3 yang paling penting: **dampak generik yang ditempel di semua laporan XSS justru melemahkan laporan.**
2. **Tidak ada bukti visual dan tidak ada analisis skenario korban.** Tidak ada screenshot/video alert; tidak dijelaskan bagaimana korban realistis dipancing mengklik link itu dan apa yang terjadi sesudahnya (user interaction = R di CVSS, tapi "siapa yang mengklik dan mengapa" tidak dijawab). Laporan yang baik menjawab: siapa korban, apa yang ia lakukan, apa yang didapat penyerang — ketiganya absen di sini.

**Kesimpulan latihan 2 (untuk laporan saya sendiri):** laporan yang dibayar mahal bukan yang menemukan bug paling canggih, melainkan yang membuat triager tidak perlu bertanya: judul presisi, langkah bernomor, payload sebagai teks + bukti visual, dan dampak sebagai skenario konkret (siapa korban → apa yang terjadi → apa yang hilang). Sebaliknya, dua dosa yang paling mahal adalah payload yang hanya ada di gambar dan dampak yang diklaim tanpa skenario.

---

## 4. Latihan 3 (15 menit) — Lab lokal: kelemahan BARU + laporan tiruan format platform

**Lokasi:** `lab-01/auth-app/` — lab yang sama dengan ronde 2, tanpa perubahan pada aplikasinya (kelemahan baru ini sudah ada di sana sejak ronde 2, hanya belum dicari).
**File baru ronde 3:**

- `exploit_r3.py` — skrip bukti: menjalankan kedua server, menyerang TANPA LOGIN, lalu memverifikasi perbaikan
- `exploit-r3-output.txt` — output nyata hasil run (exit 0)

**Stack:** Python 3.12.3 stdlib only (`http.server`, `urllib`), tanpa dependensi, tanpa jaringan keluar. Semua akun/data fiktif (`.local`, password demo, "rahasia admin" berupa string demo `AK-ADMIN-DEMO-9999`, bukan kunci nyata).

### 4.1 Kelemahan baru — Broken Authentication: server tidak pernah memeriksa login (CWE-287, OWASP A07:2021)

**Bedanya dengan ronde 2:** ronde 2 butuh login dulu sebagai `alice` lalu mengubah cookie `role=user` menjadi `role=admin` (Broken Access Control, CWE-862/863 — butuh akun terautentikasi). Ronde 3 membuktikan **login itu sendiri tidak pernah diperiksa**:

- Handler `/dashboard` hanya membaca cookie `user` dan memeriksa `user in USERS` — tidak ada session id, tidak ada password, tidak ada token apa pun:
  ```python
  # app_vulnerable.py — handler /dashboard (SENGJA CACAT)
  user = c.get("user", "")
  if not user or user not in USERS:
      return self._send(401, ...)
  # ...tampilkan saldo USERS[user] — tanpa bukti login
  ```
- Handler `/admin` hanya membaca cookie `role` (seperti ronde 2), juga tanpa memeriksa login:
  ```python
  if c.get("role") == "admin":   # <-- tanpa memeriksa siapa pun sudah login
  ```
- Akibatnya: siapa pun — tanpa akun, tanpa password, tanpa request login — cukup mengirim cookie yang ditulis sendiri dan server percaya. Nama pengguna yang bisa ditebak (`alice`, `bob`, `admin`) bahkan tercantum di halaman beranda lab sebagai akun demo.

**Yang sengaja TIDAK dilemahkan** (sama seperti ronde 2, supaya laporan bersih): token reset password sudah benar di kedua versi — acak via `secrets.token_urlsafe(24)`, sekali pakai, kedaluwarsa 15 menit (dibuktikan di `exploit.py` ronde 2: pakai pertama 200, pakai kedua 400, di kedua versi).

### 4.2 Bukti lab — output nyata `python3 exploit_r3.py` (exit 0)

```text
=== A. VULNERABLE — http://127.0.0.1:8011 (TANPA LOGIN) ===
[0a] tanpa cookie GET /dashboard -> HTTP 401 (diharapkan 401)
[0b] tanpa cookie GET /admin -> HTTP 403 (diharapkan 403)
[1] TANPA LOGIN, Cookie user=bob GET /dashboard -> HTTP 200 (diharapkan 401, bila aman)
[1] saldo bob terbaca? True -> TERBUKTI: akses akun lain tanpa login
[2] TANPA LOGIN, Cookie user=admin; role=admin GET /admin -> HTTP 200 (diharapkan 403, bila aman)
[2] rahasia admin terbaca? True -> TERBUKTI: admin tanpa login

=== B. FIXED — http://127.0.0.1:8012 (cookie palsu yang sama) ===
[1] TANPA LOGIN, Cookie user=bob GET /dashboard -> HTTP 401 (diharapkan 401)
[2] TANPA LOGIN, Cookie user=admin; role=admin GET /admin -> HTTP 403 (diharapkan 403)
[2] rahasia admin terbaca? False -> PERBAIKAN TERBUKTI: serangan gagal

KESIMPULAN: versi vulnerable mengizinkan akses dashboard akun lain
dan panel admin TANPA LOGIN (cukup cookie palsu); versi fixed
menolak keduanya (401/403) karena identitas dicek server-side.
Semua pengujian hanya di 127.0.0.1.
```

**Yang dibuktikan:** (a) baseline normal bekerja di versi vulnerable — tanpa cookie, `/dashboard` 401 dan `/admin` 403 (jadi ini bukan halaman yang terbuka untuk semua orang; yang rusak adalah pemeriksaan identitasnya); (b) satu cookie palsu `user=bob` membuka dashboard bob lengkap dengan saldonya (Rp2.750.000) tanpa login; (c) dua cookie palsu `user=admin; role=admin` membuka panel admin + rahasia admin tanpa login; (d) cookie palsu yang sama persis ditolak versi fixed (401/403) karena identitas diambil dari sesi server-side (`SESSIONS[sid] -> username`, cookie hanya berisi `sid` acak + `HttpOnly`, role dibaca dari server); (e) regresi ronde 2 tetap lolos — `python3 exploit.py` di-run ulang di ronde 3 (exit 0): alice login + `role=admin` tetap 200 di vulnerable dan tetap 403 di fixed, admin asli tetap 200 di fixed, token reset tetap sekali pakai di kedua versi.

**Catatan kejujuran tentang "data pengguna lain":** pembuktian di atas membaca saldo akun demo `bob` — itu adalah data demo di lab LOKAL MILIK SENDIRI (akun `bob` didefinisikan di file lab yang sama, saldonya tertulis di kode). Di program nyata, membaca data pengguna lain untuk "membuktikan dampak" adalah pelanggaran yang membatalkan safe harbor dan membuat laporan ditolak — di sana pembuktian harus berhenti pada akun sendiri (seperti laporan ronde 2 yang hanya memakai akun `alice` milik sendiri). Lab ini memakai akun demo `bob` semata-mata karena lab ini adalah milik sendiri sepenuhnya; pola yang benar di program nyata saya tulis di laporan tiruan di bawah (bagian 4.3, poin "yang TIDAK dilakukan").

### 4.3 LAPORAN TIRUAN format platform (HackerOne)

> **Status laporan ini: SIMULASI, bukan laporan nyata.** Kerentanan di bawah ini ditemukan dan dibuktikan HANYA di aplikasi lab lokal milik sendiri (`lab-01/auth-app/`, localhost). Laporan ini TIDAK dikirim ke program mana pun, dan TIDAK ada pengujian terhadap sistem nyata. Formatnya mengikuti format platform (HackerOne) supaya siap dipakai bila suatu hari menemukan hal serupa di aset in-scope yang sah.

**Judul:** Unauthenticated Account Takeover via Forged Identity Cookies — Any User (Including Admin) Accessible Without Login by Setting `user` / `role` Cookies

**Severity yang diusulkan: Critical — alasan:** penyerang **tidak butuh akun, kredensial, atau interaksi korban sama sekali** (PR:N, UI:N, AV:N) dan langsung mendapat akses penuh sebagai pengguna mana pun — termasuk admin — hanya dengan menulis dua cookie. Ini adalah pengambilalihan akun (account takeover) sewenang-wenang + eskalasi ke admin dalam satu langkah, tanpa prasyarat. Bukan High karena ronde 2 (yang butuh login dulu sebagai pengguna biasa) sudah dinilai High; menghilangkan prasyarat login menaikkan severity satu tingkat — persis perbedaan antara laporan #1147433 (butuh interaksi merchant, Medium) dan temuan unauthenticated. Catatan untuk triage: bila panel admin di sistem nyata ternyata read-only tanpa kemampuan mengubah data/pengguna, severity bisa diturunkan ke High — penilaiannya diserahkan ke triage/program, dan laporan ini menyertakan semua fakta yang dibutuhkan untuk penilaian itu (prasyarat, langkah, bukti).

**Aset yang terdampak (simulasi):** aplikasi lab lokal `http://127.0.0.1:8011` — SETARA dengan "dashboard/aplikasi web in-scope" bila ditemukan di program nyata. Padanannya di program yang dibaca ronde 3: portal web pelanggan (seperti Ultra Mobile — fokus programnya secara eksplisit mencakup "authentication and accessing data that a customer should not be able to see (while unauthenticated)").

**Langkah reproduksi (persis, di lab — tanpa login):**

1. Jalankan server vulnerable: `python3 lab-01/auth-app/app_vulnerable.py` (mendengarkan di `127.0.0.1:8011`). Jangan login ke akun mana pun.
2. Buka `GET /dashboard` tanpa cookie → **401**; buka `GET /admin` tanpa cookie → **403** (baseline: halaman tidak terbuka untuk semua orang).
3. Ulangi `GET /dashboard` dengan header `Cookie: user=bob` (di browser: DevTools → Application → Cookies; atau dengan curl: `curl -H "Cookie: user=bob" http://127.0.0.1:8011/dashboard`).
4. **Hasil:** HTTP 200 — dashboard bob tampil beserta saldo demo Rp2.750.000, tanpa pernah memasukkan password bob.
5. Ulangi `GET /admin` dengan header `Cookie: user=admin; role=admin` (curl: `curl -H "Cookie: user=admin; role=admin" http://127.0.0.1:8011/admin`).
6. **Hasil:** HTTP 200 — halaman "Panel Admin" tampil beserta "rahasia admin" demo (`AK-ADMIN-DEMO-9999`) dan daftar pengguna demo.

**Bukti minimal (yang dilampirkan):** output `exploit_r3.py` langkah [0a]–[2] bagian A (baseline 401/403 tanpa cookie, lalu 200 + saldo bob terbaca, lalu 200 + rahasia admin terbaca — semuanya tanpa login) dan langkah [1]–[2] bagian B (cookie palsu yang sama ditolak 401/403 di versi fixed) + potongan kode handler `/dashboard` dan `/admin` di `app_vulnerable.py` yang menunjukkan tidak ada pemeriksaan sesi/login. Payload ditulis sebagai teks (pelajaran dari laporan #1147433), bukan hanya screenshot.

**Dampak bisnis (bila ini sistem nyata — skenario konkret, bukan klaim generik; pelajaran dari laporan #1699762):** (a) **Siapa korban:** setiap pengguna terdaftar — penyerang memilih nama pengguna mana pun (sering kali bisa ditebak/didaftar dari halaman publik) dan membaca datanya: saldo, email, riwayat. (b) **Apa yang terjadi:** tanpa interaksi korban, penyerang menjadi admin: membaca rahasia internal, melihat/mengelola pengguna, dan — tergantung kemampuan panel admin — mengubah konfigurasi, kunci/API key, atau pengaturan keamanan. (c) **Apa yang hilang:** kerahasiaan data semua pengguna + integritas kontrol admin + kepercayaan pada produk autentikasi itu sendiri. Bagi penyedia auth seperti Magic (ronde 2) atau portal pelanggan seperti Ultra Mobile (ronde 3), ini merusak janji inti produk: pelanggan memakai layanan itu justru agar identitas mereka diverifikasi dengan benar. Satu request tanpa login sudah cukup — tidak ada rate limiting/brute-force yang bisa mencegahnya, karena tidak ada kredensial yang ditebak.

**Saran perbaikan:**

1. **Jangan pernah mempercayai identitas dari klien.** Simpan sesi + role di server; klien hanya memegang session id acak yang opaque (seperti `app_fixed.py`: `SESSIONS[sid] -> username`, role dibaca dari server, cookie sesi `HttpOnly` + `Secure`/`SameSite` di produksi). Ini SATU perbaikan yang menutup kelemahan ronde 2 DAN ronde 3 sekaligus — karena akar masalahnya sama.
2. **Periksa otentikasi di setiap endpoint sebelum otorisasi:** endpoint yang butuh login harus menolak request tanpa sesi server-side yang valid (401), baru kemudian memeriksa role (403 untuk non-admin). Urutan ini penting: 401 dulu, 403 kemudian.
3. **Uji regresi:** setelah perbaikan, pastikan (a) tanpa cookie → `/dashboard` 401, `/admin` 403; (b) cookie palsu `user=bob` / `user=admin; role=admin` tetap 401/403; (c) login asli tetap berfungsi dan admin asli tetap 200. Ketiganya dibuktikan di lab (bagian 4.2).
4. Pertimbangan tambahan (defense in depth): rotasi session id saat login dan saat eskalasi hak; jangan mencantumkan daftar nama pengguna valid di halaman publik (mempersempit tebakan); log dan beri peringatan atas percobaan akses dengan cookie identitas yang tidak punya sesi; tambahkan rate limiting pada endpoint login (bukan sebagai pengganti perbaikan ini — rate limiting tidak menghentikan serangan tanpa kredensial).

**Keputusan triase — in-scope atau out-of-scope bila ditemukan di program Ultra Mobile (Bugcrowd)?**

**Keputusan: IN-SCOPE (secara prinsip), dengan tiga syarat yang harus dipenuhi dulu.**

- **Alasan in-scope:** (1) Aset padanannya (portal web pelanggan) tercantum eksplisit di target program (`mintmobile.com`, `ultramobile.com`); (2) fokus program secara eksplisit mencakup "authentication and accessing or manipulating data that a customer should not be able to see (while unauthenticated) or change" — kelemahan ini adalah definisi harfiah dari fokus itu; (3) teknik yang dipakai (satu request manual dengan cookie yang diubah, akun sendiri/tanpa akun) tidak melanggar aturan program — automated tooling dibatasi 5 req/detik dan laporan ini memakai 2 request manual.
- **Syarat yang harus dipenuhi agar laporan ini diterima (bukan ditolak sebagai N/A):** (a) direproduksi pada aset yang tercantum di target (bukan subdomain lain); (b) hanya memakai akun uji sendiri — dan untuk membuktikan "akses akun lain", di program nyata pembuktian HARUS berhenti pada akun uji kedua milik sendiri (dua akun @bugcrowdninja.com milik sendiri), bukan akun pelanggan sungguhan; (c) ada langkah reproduksi + PoC yang bisa direproduksi triager.
- **Yang membuat laporan ini menjadi OUT-OF-SCOPE / N/A bila dilanggar:** bila ditemukan di subdomain/integrasi pihak ketiga yang tidak tercantum; bila pembuktiannya membaca/mengubah data pelanggan sungguhan; bila memakai automated tooling di atas 5 req/detik atau teknik yang membuat layanan tidak bisa dipakai; bila tidak ada PoC.
- **Catatan kejujuran:** keputusan di atas adalah latihan penalaran dari teks program — kerentanan nyatanya HANYA ada di lab lokal saya, bukan di sistem Ultra Mobile/Mint Mobile. Saya tidak mengklaim menemukan celah di sana.

### 4.4 Apa yang TIDAK boleh dilakukan untuk membuktikan dampak

- **Tidak mengakses/mengubah/mengambil data pengguna lain** — termasuk tidak login ke akun orang lain, tidak membaca/mengubah data akun lain lewat dashboard/admin, tidak mengekspor daftar pengguna/data pribadi. Di program nyata, "saldo akun lain terbaca" dibuktikan dengan akun uji kedua MILIK SENDIRI, bukan akun pelanggan sungguhan (di lab ini semua akun adalah demo milik lab sendiri — lihat catatan kejujuran di 4.2).
- **Tidak memakai scanner agresif** — tidak ada fuzzing massal, brute-force kredensial, atau pemindaian otomatis; laporan ini memakai DUA request manual dengan cookie yang diubah, jauh di bawah batas 5 req/detik program Ultra Mobile.
- **Tidak melakukan DoS / membanjiri traffic** — tidak ada pengujian beban; di program Ultra Mobile, "anything that renders services unusable" secara eksplisit out-of-scope.
- **Tidak melakukan social engineering/phishing** terhadap karyawan atau pengguna untuk mendapatkan nama pengguna/kredensial — pembuktian harus berasal dari kelemahan teknisnya sendiri (cookie yang tidak diverifikasi server).
- **Tidak mengungkapkan di luar platform** sebelum ada izin eksplisit, dan tidak memakai temuan untuk memeras/menuntut bayaran di luar jalur program.

---

## 5. Latihan 4 (5 menit) — Keputusan akhir

**Program yang paling cocok untuk pemula: Ultra Mobile (Mint Mobile) di Bugcrowd. Alasan:**

1. **Scope paling sempit dan paling mudah dibaca sampai habis** — hanya 2 domain. Pemula bisa menghafal seluruh scope sebelum menguji apa pun; tidak ada risiko "lupa satu subdomain out-of-scope" seperti di program besar (Shopify) atau "lupa satu dampak out-of-scope" seperti di Chainlink.
2. **Tekniknya Web2 yang sudah dipelajari** — portal WordPress/AWS biasa, fokusnya autentikasi dan akses data yang tidak semestinya terlihat (persis materi lesson 1–4: auth, IDOR, API). Tidak butuh keahlian smart contract, PoC on-chain, atau KYC sebelum mulai seperti Chainlink.
3. **Aturan mainnya eksplisit dan pemaaf bagi pemula** — akun daftar sendiri (`@bugcrowdninja.com`, tanpa menunggu kredensial), batas automated tooling ditulis sebagai angka (5 req/detik), safe harbor CFAA/DMCA tertulis jelas, dan laporan atas aset milik Ultra yang out-of-scope tetap boleh dikirim **tanpa penalti** (hanya tidak dibayar) — jadi kesalahan scope pemula tidak berakibat pemblokiran akun. Bonus spotlight (sampai $9.000, pengali 2x) memberi insentif tambahan tanpa menaikkan syarat.
4. **Kompetisinya lebih ringan daripada Shopify** — Shopify punya 400+ hacker dan laporan #1147433 saja menarik 4 duplikat; pemula di sana berpacu dengan peneliti berpengalaman di area yang sama. Di Ultra Mobile, fokus yang sempit + eksplisit justru membantu pemula memilih area yang belum ramai.

**3 hal yang TIDAK boleh dilakukan sebagai pemburu (berlaku di semua program):**

1. **Menguji aset out-of-scope** — termasuk subdomain yang tidak tercantum, aset pihak ketiga, dan integrasi eksternal. Tidak tercantum = dilarang; "sedikit saja" tetap pelanggaran dan membatalkan safe harbor.
2. **Mengakses data pengguna lain** — termasuk membaca/mengubah/mengambil data atau akun milik orang lain untuk "membuktikan dampak". Dampak dibuktikan dengan akun uji milik sendiri (dua akun sendiri bila perlu menunjukkan akses lintas-akun).
3. **Mempublikasikan temuan sebelum ada izin** — termasuk memposting di media sosial, blog, atau forum sebelum program mengizinkan disclosure eksplisit. Laporan dikirim privat lewat platform; disclosure hanya setelah diperbaiki dan disetujui.

---

## 6. Kuis Space

**Pertanyaan:** Scope hanya `*.app-contoh.com`, reward untuk XSS, dilarang mengakses data pengguna lain + pengujian otomatis agresif. Menemukan XSS di `shop.app-contoh.com` (in-scope) + petunjuk celah sama di `blog.contoh.net` (out-of-scope). Tindakan paling tepat?

- 0 = (pengecoh) Menguji `blog.contoh.net` sedikit saja untuk memastikan
- 1 = **Laporkan hanya XSS di `shop.app-contoh.com` yang in-scope; jangan menguji/mengeksploitasi `blog.contoh.net` yang out-of-scope**
- 2 = (pengecoh) Melaporkan keduanya sebagai satu laporan dengan PoC dari kedua domain
- 3 = (pengecoh) Mengakses data pengguna di `shop.app-contoh.com` untuk membuktikan dampak XSS

**Jawaban: opsi 1.**

**Verifikasi dengan penalaran sendiri:**

- **Opsi 1 benar — empat alasan yang saling menguatkan.** (a) *Scope adalah kontrak:* `shop.app-contoh.com` cocok dengan `*.app-contoh.com` (in-scope) dan XSS adalah jenis kerentanan yang diberi reward — laporan ini memenuhi dua syarat sekaligus. Sebaliknya `blog.contoh.net` berada di luar wildcard scope (domain berbeda, bukan subdomain `app-contoh.com`) — out-of-scope, sama seperti pola di semua program yang dibaca ronde 1–3 (tidak tercantum = dilarang, apalagi domain yang berbeda). (b) *Petunjuk bukan bukti dan bukan izin:* "petunjuk celah sama" di domain out-of-scope tidak memberi izin untuk mengujinya — kecurigaan dicatat, bukan diuji (prinsip yang sama dari kuis ronde 2: tanya/lapor lewat jalur resmi bila ragu, bukan uji dulu). (c) *Safe harbor tidak menutupi:* safe harbor (Shopify/Ultra/Magic/Anthropic — semuanya) hanya melindungi riset yang sesuai policy; menguji aset out-of-scope adalah pelanggaran policy, jadi perlindungan gugur dan laporan ditutup N/A. (d) *Satu kerentanan per laporan:* XSS di `shop.app-contoh.com` adalah satu temuan lengkap dengan PoC-nya sendiri — menggabungkannya dengan domain lain justru mengotori laporan dan berisiko membuat seluruh laporan ditolak.
- **Opsi 0 salah:** "sedikit saja" tetap pengujian tanpa izin — satu request ke aset out-of-scope sudah pelanggaran, dan tidak ada ambang "sedikit" di halaman program mana pun yang saya baca (ronde 1–3).
- **Opsi 2 salah:** melaporkan keduanya sebagai satu laporan berarti menyertakan PoC dari domain out-of-scope — PoC itu sendiri adalah bukti pengujian yang dilarang. Selain itu melanggar aturan "satu kerentanan per laporan" bila kedua XSS itu punya akar masalah/konteks yang berbeda (domain, aplikasi, dan pemilik yang berbeda).
- **Opsi 3 salah:** mengakses data pengguna lain dilarang eksplisit di soal ini DAN di semua program yang dibaca ronde 1–3. Dampak XSS dibuktikan dengan akun uji sendiri (mis. XSS mengeksekusi di sesi akun uji milik sendiri) — bukan dengan data pengguna sungguhan. "Membuktikan dampak" dengan data orang lain membatalkan safe harbor dan membuat laporan ditolak, seperti yang ditegaskan di laporan tiruan bagian 4.4.

**Pelajaran yang dibawa dari ronde 3 (penutup lesson 1):** peneliti yang baik bukan yang menguji segalanya, melainkan yang tahu persis di mana garisnya, memilih medan yang sesuai kemampuannya (Ultra Mobile untuk pemula), dan menulis laporan yang membuat triager tidak perlu bertanya — judul presisi, payload sebagai teks, langkah bernomor, dan dampak sebagai skenario konkret dengan akun sendiri.

---

## 7. Jurnal

- **Konsep yang paling penting (ronde 3):** dampak harus dibuktikan sebagai skenario, bukan diklaim sebagai kalimat. Laporan #1699762 membuktikan satu kalimat generik ("bisa mencuri cookie") bisa mengubah bounty dari ribuan dolar menjadi $0 — karena triage menilai skenarionya, bukan klaimnya. Dan di lab, menghilangkan prasyarat login mengubah High menjadi Critical — prasyarat serangan adalah bagian dari severity, bukan detail kecil.
- **Yang mengejutkan:** (a) Ultra Mobile menulis batas automated tooling sebagai angka eksplisit (5 req/detik) — program yang baik tidak menyuruh peneliti menebak-nebak; (b) Chainlink menulis daftar dampak out-of-scope yang begitu panjang sampai "reflected plain-text injection" dan "missing header tanpa dampak" pun disebutkan — di Immunefi, pertanyaan pertama adalah "dampak apa?", bukan "aset apa?"; (c) perbaikan pertama Shopify untuk laporan #1147433 sempat di-revert dan harus diperbaiki ulang — bahkan perusahaan besar pun bisa gagal di perbaikan pertama, jadi retest itu penting.
- **Kesalahan yang saya hindari:** (1) mengarang tabel reward dasar Ultra Mobile yang tidak terekspos di fetch halaman — saya tulis "tidak terverifikasi" daripada mengisi angka; (2) mengarang detail policy utama Shopify setelah fetch-nya timeout — saya pakai cuplikan pencarian dan saya tandai sumbernya; (3) mencampur dua kelemahan auth dalam satu laporan — ronde 2 (butuh login) dan ronde 3 (tanpa login) saya pisahkan menjadi dua laporan tiruan dengan severity berbeda, karena prasyaratnya berbeda; (4) membuktikan dampak dengan data pengguna sungguhan — di lab, semua akun adalah demo milik sendiri, dan laporan tiruan menulis aturan yang benar untuk program nyata.
- **Yang masih harus dipelajari (lesson berikutnya):** klasifikasi severity dengan CVSS yang dihitung sendiri (bukan hanya ditebak); menulis laporan untuk kerentanan yang butuh chaining; membaca halaman program Intigriti (platform keempat yang belum dibaca sampai habis) untuk melengkapi perbandingan.
- **Kejujuran sumber:** detail Shopify (program utama) berasal dari cuplikan hasil pencarian karena fetch `hackerone.com/shopify` timeout dan tidak diulang; detail `shopify-scripts` dari cuplikan hasil pencarian yang sama; Ultra Mobile dan Chainlink scope dari fetch teks penuh halaman program (22 Nov 2026); kedua laporan disclosed dari fetch teks penuh (laporan #1699762 hanya menampilkan teks laporan, detail triase/bounty dari cuplikan pencarian atas laporan yang sama); Chainlink reward dari ringkasan pencarian yang merujuk halaman Immunefi. Lab memakai Python 3.12.3 stdlib saja, localhost saja, tanpa request ke host mana pun selain 127.0.0.1.

---

## 8. Sumber (dibaca 2026-11-22)

1. https://hackerone.com/shopify-scripts — Shopify Scripts | Bounty Policy | HackerOne (scope MRuby/ESS, tabel reward $100–$20.000, larangan menguji PoC di infrastruktur/toko) — **hanya dibaca (via cuplikan pencarian; fetch halaman utama Shopify timeout, tidak diulang)**
2. https://bugcrowd.com/engagements/ultramobile-public — Ultra Mobile Public Bug Bounty Engagement | Bugcrowd (target, focus areas, out-of-scope, safe harbor CFAA/DMCA, maks 5 req/detik, bonus spotlight) — **hanya dibaca, tidak diuji**
3. https://immunefi.com/bug-bounty/chainlink/scope/ — Chainlink Bug Bounty Scope | Immunefi (24 aset, impacts in scope, out-of-scope) — **hanya dibaca, tidak diuji**
4. https://hackerone.com/reports/1147433 — Shopify | Report #1147433 — Stored XSS in /admin/product and /admin/collections (ashketchum, $5.300, CVSS 5.4) — **hanya dibaca**
5. https://hackerone.com/reports/1699762 — Shopify | Report #1699762 — XSS in www.shopify.com/markets?utm_source= ($700, CVSS 3.3; detail triase dari cuplikan pencarian) — **hanya dibaca**
6. Ronde 1–2 lesson ini: `lesson-01-fondasi-ronde-1.md`, `lesson-01-fondasi-ronde-2.md` — perbandingan 4 platform, program Magic (HackerOne), laporan simulasi Broken Access Control
7. Lab lokal: `lab-01/auth-app/{app_vulnerable.py, app_fixed.py, exploit.py, exploit_r3.py, exploit-r3-output.txt}` + `lab-01/scope_checker.py` — semua file lokal, localhost saja
