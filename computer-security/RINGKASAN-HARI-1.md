# RINGKASAN — Computer Security Hari-1 — Pelajaran 01–08

**Status: SELESAI — 8/8 Mahir (3 ronde), terverifikasi langsung di dashboard.**

## Angka dashboard (terverifikasi live via `getDashboard`, ~11:10 WIB)

| Metrik | Nilai |
|---|---|
| todayDone | **8/8** |
| masteredTotal | **8** (dari 64 topik kurikulum = 12,5%) |
| completedTotal | 8 |
| reviewsDue | **0** |
| XP | **1400** |
| Streak | **1** |
| Level | **Dasar** (level berikut di 16) |
| Semua pelajaran | completed=true, mastered=true, roundsDone=3, quizCorrect=true |

Set hari-1 terverifikasi BERSIH sebelum belajar (skill `curriculum_progress_verification`): 8 pelajaran, 1 per jalur, semua topik #1 tiap jalur, semua tanggal 2026-11-22, belum ada yang selesai. Tidak ada topik terlewat — tidak ada studi file tambahan yang diperlukan.

## File studi

`~/workspace/brio-belajar/bounty-security/2026-11-22/` — **24 file studi (8 pelajaran × 3 ronde), 7.449 baris** + 7 folder lab (`lab-01`–`lab-07`; L8 tanpa folder lab karena membaca disclosure publik + file skill lokal):

- Ronde 1: 2.651 baris (L1 283, L2 416, L3 415, L4 199, L5 205, L6 463, L7 291, L8 379)
- Ronde 2: 2.331 baris (L1 250, L2 353, L3 481, L4 161, L5 214, L6 425, L7 236, L8 211)
- Ronde 3: 2.467 baris (L1 249, L2 375, L3 566, L4 209, L5 232, L6 394, L7 249, L8 193)

## Per pelajaran (3 ronde)

### L1 — Fondasi & Aturan Main: apa itu bug bounty (PortSwigger Academy)
- R1: empat platform (HackerOne, Bugcrowd, Intigriti, Immunefi) dari sumber nyata; program Anthropic di HackerOne dibaca langsung.
- R2: membaca satu halaman program sampai habis (Magic di HackerOne) + lab auth lokal: cookie `role` bisa diubah → naik jadi admin; diperbaiki dengan session server-side.
- R3: bandingkan 3 program nyata (Shopify/HackerOne, Ultra Mobile/Bugcrowd, Chainlink/Immunefi) + nilai 2 laporan disclosed (Stored XSS #1147433 $5.300 vs Reflected XSS #1699762 $700 — dampak harus dibuktikan dengan skenario realistis, bukan diklaim). Lab baru: **login itu sendiri tidak pernah diperiksa** — tanpa login, cukup cookie `user=bob`/`user=admin; role=admin` dan server percaya. Prasyarat serangan turun dari "butuh akun" jadi "butuh nol akun", severity naik satu tingkat.
- Kuis ronde 3: opsi **1** (hanya aset in-scope).

### L2 — Recon & OSINT: enumerasi subdomain (crt.sh, DNS, wordlist)
- R1: CT log nyata — crt.sh example.com: 85 baris sertifikat → 12 nama mentah → 6 subdomain. **Hasil wordlist DNS dinyatakan TIDAK VALID**: resolver stub VM (`198.19.0.1`) menjawab semua query dengan IP sintetis berurutan — dibuktikan dengan kontrol wildcard.
- R2: triangulasi 3 sumber atas 8 subdomain dummy `lab.local`; `/etc/hosts` read-only (squashfs bind-mount) → dipakai zone file sebagai ganti.
- R3: perbandingan 3 metode + deteksi wildcard dengan **hipotesis pra-registrasi** — keempat prediksi cocok 100%. Stub resolver memberi IP sintetis BARU per query, jadi filter berbasis IP saja akan meloloskan 12 false positive.
- Kuis ronde 3: opsi **1**.

### L3 — Web Injeksi & XSS: SQL injection (union, error-based, blind)
- R1: keempat teknik dibuktikan di lab lokal — union mengekstrak `administrator:s3cure-admin-99`; blind boolean mengekstrak `S3cr3t-L4b-2026`; time-based 0,80 dtk vs 0,00 dtk; endpoint aman (parameterized) tidak bocor apa-apa.
- R2: time-based blind lokal (`/blind`, `sleep_ms`) mengekstrak `s3c` secara manual.
- R3: **blind boolean dengan oracle "Welcome back"** — endpoint `/blind-bool` baru: selalu HTTP 200, tanpa data/error, satu-satunya sinyal adalah muncul/hilangnya "Welcome back". Password administrator terekstrak **lengkap `s3cure-admin-99` dalam 283 request / 0,23 dtk** (268 tebakan salah + 15 benar, semua dicatat). UNION dieksekusi tapi tidak mengekstrak (tidak ada data di body); error-based gagal (error ditelan). Perbandingan terukur: boolean 0,23 dtk vs time-based ~15,23 dtk (75 dtk dengan `pg_sleep(5)`). Decision tree 4 langkah + 3 kesalahan umum yang benar-benar ditemui (draf hanya mencetak tebakan benar; rasio "~464×" adalah artefak pembagian dengan penyebut ~0; "Welcome back muncul setelah UNION" bukan berarti UNION berhasil).
- Kuis ronde 3: opsi **2** (blind boolean-based).

### L4 — Web Akses, Auth & Logika: broken access control & IDOR/BOLA
- R1: IDOR dibuktikan (alice membaca data bob, HTTP 200) lalu diperbaiki (403 dengan satu cek ownership).
- R2: varian redirect-leak — server jawab 302 ke akun sendiri tapi body tetap berisi data carlos; hanya raw response yang menunjukkannya.
- R3: **UUID bukan pengamanan** — UUID v4/v5 tidak bisa ditebak (~2^122), tapi bukan secret: UUID carlos bocor lewat tautan blog publik `/blog` → `/my-account?id=<UUID>` dan server tetap menyerahkan data tanpa cek kepemilikan. Perbaikan: cek ownership SEBELUM cek keberadaan (agar tidak jadi oracle).
- Kuis ronde 3: opsi **1**.

### L5 — API & Web Modern: OWASP API Security Top 10
- R1: peta lengkap API Top 10 2023 dari owasp.org + lab BOLA `/api/users/<id>`.
- R2: BOLA + excessive data exposure + mass assignment di API v2 orders. **Koreksi atas brief**: mass assignment di 2023 adalah API3 BOPLA, bukan API8 (API8:2023 = Security Misconfiguration).
- R3: mass assignment (API3) + perbaikan terverifikasi + kasus kuis BFLA dibuktikan terpisah (DELETE endpoint admin dipanggil dengan token normal → 200, akun terhapus).
- Kuis ronde 3: opsi **1** (API5 BFLA).

### L6 — Smart Contract & Web3: fondasi audit (Ethernaut)
- R1: EVM & state lewat simulasi Python (tanpa forge/solc — tidak tersedia); `msg.sender` vs `tx.origin`.
- R2: simulasi Ethernaut Telephone 4 skenario. **Koreksi atas brief**: kode Ethernaut asli memeriksa `tx.origin != msg.sender`, bukan `== owner`.
- R3: Telephone dengan **layout storage slot 0** (owner = `SLOAD(0)`, `changeOwner` = `SSTORE(0)`) + frame debugger + verifikasi patch (12/12 assertion lulus).
- Kuis ronde 3: opsi **1**.

### L7 — Tools & Otomasi: Burp Suite (proxy, history, repeater)
- R1–R2: **Burp Suite tidak tersedia** — dipakai substitusi Python (proxy/repeater/intruder lokal), dicatat jujur. R2: workflow History→Repeater atas IDOR (4 iterasi terkontrol: carlos/admin 200, tidak ada 404, kontrol wiener identik).
- R3: blind SQLi conditional-response lewat workflow Proxy→History→Repeater — mode cookie `TrackingId` ditambahkan ke `/blind-bool` (tabel `tracking`, seed `abc123`→wiener). **9 percobaan Repeater manual** (tanpa Intruder): 3 karakter pertama password administrator = `s3c` (cocok dengan `s3cure-admin-99` L3). Kuis terverifikasi di lab: `role=admin` di cookie mengubah TAMPILAN (panel admin muncul) tapi `GET /api/admin` tetap **403** — perubahan tampilan saja, bukan privilege escalation. **2 bug nyata ditemukan & diperbaiki**: (1) query cookie memakai kolom `id` yang tidak ada di tabel `tracking` → oracle mati total, terlihat persis seperti "tidak ada celah"; (2) payload tanpa `-- ` menghasilkan kutip ganda → false negative senyap pada tebakan benar. Pelajaran: bila oracle selalu FALSE, curigai sintaks dulu.
- Kuis ronde 3: opsi **1**.

### L8 — Triage, Laporan & Validasi: Gerbang 7 Pertanyaan
- R1: gerbang 7 pertanyaan dari skill web3-bug-bounty-hunting diterapkan retrospektif ke 3 disclosure HackerOne (IBM blind SQLi #4152726, Starbucks SQLi #531051, Shopify stored XSS #1147433 — semua VALID).
- R2: satu temuan tiga varian XSS — PoC kuat lolos 7/7; self-XSS dan varian ubah-judul dibunuh.
- R3: **sprint triase 30 menit atas 3 temuan berbeda jenis** dari lab lokal: 1 lolos, 2 dibunuh (reflected XSS lolos 7/7; SQL error-leak dibunuh; self-XSS dibunuh). Pelajaran: refleksi yang sama bisa valid atau tidak — yang membedakan adalah di sesi siapa ia tereksekusi dan apa yang bisa dilakukan penyerang setelahnya.
- Kuis ronde 3: opsi **1**.

## Kuis Space (catatan)

Kuis ronde 1 **identik di semua 8 pelajaran** — jawaban benar opsi 1: satu-satunya tempat sah berlatih di luar lab pribadi adalah aset yang secara eksplisit in-scope pada program bounty yang mengizinkan. Semua opsi lain salah (situs publik, perusahaan besar, VPN bukan izin).

Jawaban kuis ronde 3 (semua terverifikasi di lab masing-masing): L1→1, L2→1, L3→2, L4→1, L5→1, L6→1, L7→1, L8→1.

## Kejujuran & batasan

- **Aturan keras scope dipatuhi penuh**: tidak ada scan/test terhadap target apa pun. Semua lab di localhost / aplikasi milik sendiri / data fiktif. Program nyata hanya DIBACA halamannya (pasif), tidak diuji.
- **Substitusi yang dicatat jujur di tiap file**: PortSwigger Academy butuh browser (tidak tersedia bagi subagent) → versi lokal dari pola lab yang sama; Burp Suite tidak terinstal → substitusi proxy/repeater Python; forge/solc tidak ada → simulasi Python atas logika kontrak; Dart/Flutter tidak relevan di sini. Tidak ada substitusi yang diklaim sebagai tool aslinya.
- **Temuan yang dinyatakan tidak valid**: hasil wordlist DNS ronde 1 L2 (resolver stub VM menjawab semua query); fetch halaman utama Shopify di HackerOne timeout dan tidak diulang — detail programnya diambil dari cuplikan pencarian dan ditandai.
- Server lab dimatikan setelah tiap run; tidak ada proses lab tersisa.
- Insiden proses: 5 kegagalan transient "space worker overloaded" saat generate review ronde 2 (L1, L3, L4, L6, L8) — retry 1× berhasil semua. L7 ronde 3 sempat mencatat 2 bug lab-nya sendiri (lihat atas) — keduanya diperbaiki dan diregresi (exploit L3 dijalankan ulang penuh pasca-edit, exit 0).

## Berikutnya

- Hari-2 (23 Nov): topik #2 tiap jalur, 8 pelajaran, 3 ronde sampai Mahir. Kurikulum: 8/64 (12,5%); selesai 29 Nov bila 8/hari.
- Konfirmasi Melatix yang masih tertunda: apakah Space Bounty-Security kini terbuka setelah pengisian pelajaran 21 Nov malam (ditanyakan 21:40 WIB 21 Nov).
