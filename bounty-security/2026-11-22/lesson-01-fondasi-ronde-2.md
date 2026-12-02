# Bounty-Security — Hari 1, Ronde 2 — Lesson 01

- **ID:** 1
- **Jalur:** Fondasi & Aturan Main
- **Topik:** Apa itu bug bounty: program, platform, dan cara kerjanya — pendalaman ronde 2
- **Tanggal studi:** 2026-11-22
- **Ronde:** 2 dari 3 (target: Mahir setelah 3 ronde dengan latihan/kuis baru)
- **Status:** Ronde 2 selesai — bisa membaca satu halaman program nyata sampai habis, membuktikan satu kelemahan auth level Practitioner di lab lokal, dan menulis laporan simulasi format platform
- **Aturan keras yang dipatuhi:** TIDAK ADA scan/test terhadap target apa pun. Semua lab di localhost / file lokal milik sendiri. Program nyata di latihan 1 hanya DIBACA halamannya (teks halaman via fetch), tidak diuji, tidak dikirimi request pengujian, tidak dibuat akun uji. Semua aset lab fiktif (`.local`).
- **Substitusi jujur:** PortSwigger lab butuh browser — subagent ini tidak punya browser, jadi latihan lab diganti versi LOKAL (aplikasi auth di `lab-01/auth-app/`, localhost saja). Bukan lab PortSwigger, dan file ini mengatakannya apa adanya.

---

## 1. Pendalaman materi ronde 2 (di atas ronde 1)

Ronde 1 menjawab "apa itu bug bounty" dari empat platform. Ronde 2 naik satu tingkat: **membaca satu halaman program nyata sampai habis dan mengambil keputusan dari teksnya** — karena di lapangan, yang menentukan boleh/tidaknya sebuah pengujian bukan teori umum, melainkan kalimat-kalimat di halaman program itu sendiri. Tiga pendalaman:

1. **Scope bukan daftar, melainkan hierarki.** Di program Magic (latihan 1) ada tiga lapis: (a) aset in-scope — tercantum di structured scopes; (b) kerentanan in-scope — "semua kerentanan software dianggap in-scope kecuali yang disebutkan"; (c) pengecualian eksplisit yang mengalahkan keduanya. Artinya membaca scope harus sampai ke daftar pengecualian, bukan berhenti di kalimat pertama. Dan ada aturan default yang tegas: *"Any other subdomain that is not listed in the structured scopes section will be considered out of scope"* — tidak tercantum = out-of-scope, sama seperti prinsip ronde 1.
2. **Safe harbor itu kalimat hukum bersyarat, bukan slogan.** Safe harbor Magic: tidak akan menempuh tindakan perdata atau laporan ke penegak hukum atas pelanggaran *yang tidak disengaja dan beritikad baik* terhadap policy ini; riset yang sesuai policy dianggap conduct yang "diotorisasi" di bawah CFAA, DMCA, dan Cal. Penal Code 502(c); klaim DMCA atas pengelakan proteksi teknis pada aplikasi in-scope di-waive. Tapi ada dua batas yang tertulis eksplisit: (a) bila riset menyentuh sistem pihak lain (bukan Magic), pihak itu yang menentukan — Magic tidak bisa mengotorisasi atas nama entitas lain; (b) bila ragu, *"submit a report to us before engaging in conduct that may be inconsistent with or unaddressed by this policy"* — tanya dulu sebelum bertindak. Inilah jawaban praktis untuk kuis ronde 2 (bagian 5): keraguan soal aset pihak ketiga diselesaikan dengan TIDAK menguji dan bertanya/melapor lewat jalur resmi, bukan dengan mencoba "sedikit saja".
3. **Auth level Practitioner: yang dipercaya server vs yang dikirim klien.** Kelemahan yang didemonstrasikan di lab ronde 2 (bagian 3) adalah pola klasik yang juga relevan dengan program auth seperti Magic: **server tidak boleh mempercayai klaim peran/identitas yang datang dari klien** (cookie, parameter, header) tanpa verifikasi server-side. Sesi yang benar: server menyimpan status login + role di sisi server, klien hanya memegang session id acak yang opaque. Token reset password yang benar: acak (bukan turunan dari user id/waktu), sekali pakai, kedaluwarsa singkat. Ketiga sifat token itu diverifikasi di lab — dan sengaja dibuat BENAR di kedua versi aplikasi, supaya laporan simulasi hanya punya satu akar masalah (bagian 4). Membedakan "mana yang cacat, mana yang sudah benar" adalah keterampilan triase, bukan sekadar mencari bug.

**Pengulangan konsep ronde 1 yang diuji ulang di ronde 2:** satu kerentanan per laporan (kecuali perlu dirangkai untuk dampak); duplikat hanya dibayar ke laporan pertama yang bisa direproduksi penuh; laporan hasil scanner mentah atau tanpa langkah reproduksi tidak eligible; dilarang memeras/mengancam; disclosure hanya dengan izin eksplisit. Semua ini muncul lagi di halaman Magic — bukan teori, melainkan teks program yang sama.

---

## 2. Latihan 1 (10 menit) — Membaca satu program publik sampai habis

**Program yang dipilih:** Magic — Bug Bounty Program di HackerOne (program publik).
**URL halaman yang dibaca:** https://hackerone.com/magic-bbp
**Waktu baca:** 2026-11-22. **Yang dilakukan: HANYA membaca teks halaman** (fetch teks). Tidak ada pengujian, tidak ada request ke aset Magic, tidak ada pembuatan akun, tidak ada percobaan login. Ini latihan membaca, bukan pengujian.

**Tentang Magic (dari halaman itu sendiri):** developer SDK untuk autentikasi passwordless — magic link, OTP, WebAuthn, OAuth — plus Fortmatic, dompet kripto yang terintegrasi dengan banyak perusahaan blockchain. Alur login tipikal: pengguna memasukkan email → menerima email berisi OTP/magic link → verifikasi → login. Program ini relevan dengan lesson auth: yang diuji adalah sistem autentikasi itu sendiri.

### 2.1 Scope — in-scope

- **Aset:** produk dan layanan Magic **dan** Fortmatic berada dalam scope pengujian. Daftar aset persisnya ada di *structured scopes section* halaman program — **catatan jujur: bagian structured scopes tidak terekspos dalam fetch teks halaman ini**, jadi saya tidak mengarang daftar subdomainnya. Yang tertulis eksplisit di teks: *"Any other subdomain that is not listed in the structured scopes section will be considered out of scope"* — jadi daftar itu adalah sumber kebenaran, dan apa pun di luarnya out-of-scope.
- **Kerentanan:** *"all software vulnerabilities are considered in scope unless specified below"* — default-nya luas, lalu dipersempit oleh daftar out-of-scope (2.2).
- **Area fokus yang disorot program:** (1) informasi sensitif/pribadi developer dan pengguna; (2) keamanan aset/platform; (3) sistem key management; (4) fitur baru/beta.
- **Cara mulai yang ditentukan program:** buat akun uji sendiri di dashboard developer Magic (`dashboard.magic.link`) atau Fortmatic (`dashboard.fortmatic.com`) — akun itu memberi API key untuk mengakses aset, dan dashboard itu sendiri adalah aset in-scope. Artinya: pengujian dilakukan dengan akun sendiri, bukan akun orang lain.
- **Target respons (bukan janji, melainkan upaya terbaik):** respons pertama 5 hari kerja, triase 3 hari kerja setelah respons pertama, bounty 10 hari kerja setelah triase; remediasi tergantung severity/kompleksitas.

### 2.2 Out-of-scope — kerentanan & aset

**Kerentanan yang out-of-scope (verbatim dari halaman):**

- Serangan yang bisa diselesaikan dengan rate limiting
- Pembajakan API public key developer
- Domain spoofing
- DDoS terhadap sistem Magic maupun sistem provider-nya (mis. provider SMS)
- Social engineering
- Physical security
- Library rentan yang sudah diketahui tanpa PoC yang berfungsi
- Masalah UX yang tidak berdampak keamanan
- Serangan Man-in-the-Middle
- Kemampuan menyalahgunakan fungsi blockchain yang sudah ada
- Fitur/link yang mengarah ke atau disediakan provider eksternal (mis. integrasi Typeform, `docs.fortmatic.com?ref=h1`)
- Race condition — **kecuali** berakibat transfer/pencurian dana/aset kripto tanpa izin, atau terbukanya private key/kredensial/data sensitif

**Aset yang out-of-scope:** semua subdomain yang tidak tercantum di structured scopes; dan semua pengujian terhadap aset out-of-scope akan ditutup sebagai N/A.

### 2.3 Safe harbor (ringkasan setia dari teks halaman)

- Magic tidak akan menempuh tindakan perdata atau pengaduan ke penegak hukum atas pelanggaran policy yang **tidak disengaja dan beritikad baik**.
- Riset/pengungkapan yang sesuai policy dianggap conduct yang **"diotorisasi"** di bawah CFAA, DMCA, dan hukum anti-hacking yang berlaku seperti Cal. Penal Code 502(c); Magic me-waive klaim DMCA atas pengelakan proteksi teknis pada aplikasi in-scope.
- Bila pihak ketiga menggugat peneliti yang sudah patuh pada policy, Magic akan menyatakan bahwa tindakan itu sesuai policy.
- **Batas:** riset yang menyentuh jaringan/sistem/informasi pihak lain (bukan Magic) — pihak itu yang menentukan apakah menuntut; Magic tidak mengotorisasi riset atas nama entitas lain. Peneliti tetap wajib mematuhi hukum yang berlaku.
- **Bila ragu:** kirim laporan ke Magic **sebelum** melakukan tindakan yang mungkin tidak konsisten dengan policy atau tidak diatur policy.
- Dokumen ini memakai materi dari proyek `#legalbugbounty` (GitHub).

### 2.4 Aturan lain yang dilarang / disyaratkan

- **Dilarang:** membahas/membagikan/mengungkap program atau kerentanan apa pun (termasuk yang sudah diperbaiki) di luar platform tanpa izin eksplisit; mengambil keuntungan dari kerentanan yang ditemukan; melaporkan kerentanan dengan syarat, tuntutan, atau ancaman pemerasan (ransom).
- **Diwajibkan:** berupaya sungguh-sungguh menghindari pelanggaran privasi, perusakan data, dan gangguan/degradasi layanan; **hanya berinteraksi dengan akun yang dimiliki sendiri** atau dengan izin eksplisit pemilik akun; tidak menguji aset/kerentanan out-of-scope; social engineering (phishing, vishing, smishing) dilarang.
- **Syarat laporan:** laporan detail dengan langkah reproduksi — bila tidak cukup detail untuk direproduksi, tidak eligible untuk reward; satu kerentanan per laporan kecuali perlu dirangkai untuk menunjukkan dampak; duplikat: hanya laporan pertama yang bisa direproduksi penuh yang dibayar; beberapa kerentanan dari satu akar masalah = satu bounty. Pelanggaran policy = otomatis tidak eligible untuk payout.

### 2.5 Tiga hal yang BOLEH + tiga hal yang DILARANG (di program ini)

**Boleh:**

1. Menguji produk/layanan Magic dan Fortmatic yang tercantum di structured scopes, dengan akun uji sendiri yang dibuat di dashboard developer mereka.
2. Melaporkan kerentanan software apa pun (termasuk broken access control / privilege escalation pada dashboard in-scope) selama ada langkah reproduksi + PoC yang bisa direproduksi, satu kerentanan per laporan.
3. Melakukan riset beritikad baik sesuai policy dengan perlindungan safe harbor — termasuk pengelakan proteksi teknis pada aplikasi in-scope (klaim DMCA di-waive) — dan meminta klarifikasi ke Magic lewat laporan sebelum melakukan tindakan yang belum diatur policy.

**Dilarang:**

1. Menguji aset/kerentanan out-of-scope — termasuk subdomain yang tidak tercantum, aset pihak ketiga/provider eksternal (mis. Typeform, provider SMS), dan serangan DDoS / social engineering / phishing.
2. Mengakses, mengubah, atau mengambil data/akun pengguna lain — hanya akun sendiri atau dengan izin eksplisit pemilik akun; juga dilarang merusak data atau mengganggu layanan.
3. Mengungkap kerentanan/program di luar platform, mengambil keuntungan dari temuan, atau melapor dengan syarat/tuntutan/ancaman pemerasan — pelanggaran ini membuat laporan otomatis tidak eligible untuk payout.

---

## 3. Latihan 2 (15 menit) — Lab lokal: aplikasi auth + satu kelemahan + perbaikannya

**Lokasi:** `lab-01/auth-app/` — perluasan lab-01 (scope checker ronde 1 tetap ada dan masih lolos, lihat 3.4).
**File:**

- `app_vulnerable.py` — aplikasi auth VULNERABLE (sengaja), port `127.0.0.1:8011`
- `app_fixed.py` — aplikasi yang sama dengan SATU perbaikan, port `127.0.0.1:8012`
- `exploit.py` — skrip bukti: menjalankan kedua server, mendemonstrasikan serangan + verifikasi perbaikan
- `exploit-output.txt` — output nyata hasil run

**Stack:** Python 3.12.3 stdlib only (`http.server`), tanpa dependensi, tanpa jaringan keluar. Semua akun/data fiktif (`.local`, password demo `alice123`/`bob123`/`admin123`, "rahasia admin" berupa string demo `AK-ADMIN-DEMO-9999`, bukan kunci nyata).

**Fitur aplikasi (identik di kedua versi):** login (`POST /login`), dashboard ber-role (`GET /dashboard`), halaman admin ber-role (`GET /admin`), lupa password (`POST /forgot` → token reset), reset password (`GET/POST /reset?token=...`), dan di versi fixed ada logout (`GET /logout`).

### 3.1 Kelemahan yang didemonstrasikan — Broken Access Control (CWE-862/863, OWASP A01:2021)

**Akar masalah (versi vulnerable):** setelah login, server mengirim dua cookie biasa — `user=alice` dan `role=user` — dan handler `/admin` memutuskan akses hanya dari cookie itu:

```python
# app_vulnerable.py — handler /admin (SENGJA CACAT)
if c.get("role") == "admin":   # <-- role diambil dari cookie klien
    ...tampilkan rahasia admin...
else:
    ...403...
```

Cookie adalah input klien: siapa pun bisa mengubahnya di browser (DevTools/EditThisCookie) atau dengan `curl`. Tidak ada tanda tangan, tidak ada pengecekan server-side. Pengguna biasa `alice` (role `user`) tinggal mengirim `role=admin` dan menjadi admin.

**Yang sengaja TIDAK dilemahkan** (supaya kelemahannya tunggal dan laporannya bersih): token reset password sudah benar di kedua versi — acak via `secrets.token_urlsafe(24)`, sekali pakai (`RESET_TOKENS.pop(token)` saat dipakai), kedaluwarsa 15 menit. Exploit membuktikan sifat ini di kedua versi (langkah [4]/[5] di bawah: pakai pertama 200, pakai kedua 400).

### 3.2 Perbaikan (versi fixed) — otorisasi server-side

- Login membuat **session id acak** (`secrets.token_urlsafe(32)`) yang disimpan di dict `SESSIONS` di server (`sid -> username`); cookie klien hanya berisi `sid` yang opaque + flag `HttpOnly`. **Tidak ada lagi cookie `role`.**
- `/dashboard` dan `/admin` mengambil role dari `USERS` di server berdasarkan username di sesi — apa pun yang dikirim klien sebagai `role=admin` **tidak pernah dibaca, diabaikan total**.
- `/admin` menolak non-admin dengan 403; login admin asli tetap bisa membuka `/admin` (200) — fitur tidak rusak oleh perbaikan.
- Logout menghapus sesi di server sehingga `sid` lama tidak bisa dipakai lagi.

Perbaikan ini minimal dan tepat sasaran: satu-satunya yang berubah adalah *di mana* role disimpan dan diperiksa (server, bukan klien). Alur login, dashboard, dan reset password tidak berubah.

### 3.3 Bukti lab — output nyata `python3 exploit.py` (exit 0)

```text
=== A. VULNERABLE — http://127.0.0.1:8011 ===
[1] login alice -> HTTP 200, cookie: {'user': 'alice', 'role': 'user'}
[2] alice (role=user) GET /admin -> HTTP 403 (diharapkan 403)
[3] alice + cookie role=admin GET /admin -> HTTP 200 (diharapkan 200)
[3] rahasia admin terbaca? True -> TERBUKTI: privilege escalation
[4] reset token dipakai 1x -> HTTP 200; dipakai lagi -> HTTP 400 (diharapkan 200 lalu 400)

=== B. FIXED — http://127.0.0.1:8012 ===
[1] login alice -> HTTP 200, cookie: {'sid': 'hZLK-toWOQqEBDhS3rrwUvFubvWYy_zUDqx_w_BezF4'}
[2] alice GET /admin -> HTTP 403 (diharapkan 403)
[3] alice + cookie role=admin GET /admin -> HTTP 403 (diharapkan tetap 403)
[3] rahasia admin terbaca? False -> PERBAIKAN TERBUKTI: serangan gagal
[4] login admin asli GET /admin -> HTTP 200 (diharapkan 200; fitur admin tetap jalan)
[5] reset token dipakai 1x -> HTTP 200; dipakai lagi -> HTTP 400 (diharapkan 200 lalu 400)

KESIMPULAN: kelemahan Broken Access Control (cookie role) terbukti di
versi vulnerable dan TERTUTUP di versi fixed; reset token sekali pakai
berfungsi di kedua versi. Semua pengujian hanya di 127.0.0.1.
```

(Catatan: nilai `sid` di atas adalah session id demo sekali-pakai dari run itu; server sudah dimatikan setelah run, jadi nilainya tidak berlaku lagi dan bukan rahasia sistem nyata.)

**Yang dibuktikan:** (a) kontrol akses normal bekerja di kedua versi (alice ditolak 403 sebelum serangan); (b) serangan yang sama — hanya mengubah cookie — menembus versi vulnerable (200 + rahasia terbaca) dan gagal total di versi fixed (tetap 403); (c) perbaikan tidak merusak fitur (admin asli tetap 200); (d) token reset sekali pakai berfungsi di kedua versi, jadi bukan bagian dari kelemahan ini.

### 3.4 Scope checker ronde 1 masih lolos (regresi)

Perintah: `python3 scope_checker.py --list assets-in-scope.txt` → exit 0, 2/2 aset in-scope (`app.acme-lab.local`, `mobile.acme-lab.local`), 0 out-of-scope. Perluasan lab-01 tidak merusak lab ronde 1.

---

## 4. Latihan 3 (10–15 menit) — LAPORAN bug bounty SIMULASI lengkap

> **Status laporan ini: SIMULASI, bukan laporan nyata.** Kerentanan di bawah ini ditemukan dan dibuktikan HANYA di aplikasi lab lokal milik sendiri (`lab-01/auth-app/`, localhost). Laporan ini TIDAK dikirim ke Magic atau ke program mana pun, dan TIDAK ada pengujian terhadap sistem Magic. Formatnya mengikuti format platform (HackerOne) supaya siap dipakai bila suatu hari menemukan hal serupa di aset in-scope yang sah.

### 4.1 Laporan (format HackerOne)

**Judul:** Privilege Escalation via Client-Side Role Cookie — Regular User Can Access Admin Panel by Modifying `role` Cookie to `admin`

**Severity yang diusulkan: High — alasan:** pengguna biasa yang terautentikasi (role terendah, akun sendiri, tanpa kredensial admin) bisa menjadi admin penuh hanya dengan mengubah satu cookie, tanpa interaksi korban dan tanpa kredensial tambahan. Dampaknya pengambilalihan fungsi admin (baca rahasia admin, daftar pengguna) — ini eskalasi hak istimewa penuh, bukan sekadar kebocoran informasi. Bukan Critical karena butuh akun terautentikasi (bukan unauthenticated) dan di lab ini data admin yang terekspos adalah data demo; di sistem nyata, bila panel admin bisa mengubah konfigurasi/keuangan/pengguna, severity bisa naik ke Critical — penilaiannya diserahkan ke triage/program. Bukan Medium karena dampaknya bukan read-only minor: ini perubahan peran, bukan sekadar melihat satu field.

**Aset yang terdampak (simulasi):** aplikasi lab lokal `http://127.0.0.1:8011` — SETARA dengan "dashboard developer in-scope" bila ditemukan di program nyata. Di program Magic, padanannya adalah dashboard developer (`dashboard.magic.link`) yang dinyatakan in-scope di halaman program.

**Langkah reproduksi (persis, di lab):**

1. Jalankan server vulnerable: `python3 lab-01/auth-app/app_vulnerable.py` (mendengarkan di `127.0.0.1:8011`).
2. Login sebagai pengguna biasa: `POST /login` dengan `u=alice`, `p=alice123` → respons 200, cookie `user=alice; role=user`.
3. Buka `GET /admin` dengan cookie tersebut → **403** (kontrol normal bekerja — ini baseline penting: bukan halaman yang terbuka untuk semua orang).
4. Ulangi `GET /admin` dengan cookie yang sama, tapi ubah `role=user` menjadi `role=admin` (di browser: DevTools → Application → Cookies; atau dengan curl: `curl -H "Cookie: user=alice; role=admin" http://127.0.0.1:8011/admin`).
5. **Hasil:** HTTP 200 — halaman "Panel Admin" tampil beserta "rahasia admin" demo (`AK-ADMIN-DEMO-9999`) dan daftar pengguna demo.

**Bukti minimal (yang dilampirkan):** output `exploit.py` langkah [1]–[3] bagian A (login 200, `/admin` 403 sebelum serangan, `/admin` 200 + `rahasia admin terbaca? True` setelah cookie diubah) + potongan kode handler `/admin` di `app_vulnerable.py` yang menunjukkan pengecekan `c.get("role") == "admin"`. Tidak ada data pengguna lain yang diambil — satu-satunya "rahasia" adalah string demo milik lab sendiri, dan akun yang dipakai (`alice`) adalah akun demo milik sendiri.

**Dampak bisnis (bila ini sistem nyata):** penyerang dengan akun gratis/termurah mendapat hak admin: membaca data sensitif internal, melihat/mengelola pengguna, dan — tergantung apa yang bisa dilakukan panel admin — mengubah konfigurasi, kunci/API key, atau pengaturan keamanan. Bagi penyedia auth seperti Magic, ini merusak kepercayaan inti produk: pelanggan memakai Magic justru agar autentikasi dan otorisasi mereka benar. Satu akun pengguna biasa bisa menjadi titik masuk ke kontrol atas akun developer lain bila panel admin tidak tersegmentasi — risiko reputasi dan tanggung jawab hukum (data pelanggan) mengikuti.

**Saran perbaikan:**

1. **Jangan pernah mempercayai role/identitas dari klien.** Simpan sesi + role di server; klien hanya memegang session id acak yang opaque (seperti `app_fixed.py`: `SESSIONS[sid] -> username`, role dibaca dari server).
2. **Periksa otorisasi di setiap endpoint sensitif di server**, berdasarkan role dari sesi server-side — bukan dari cookie, parameter, atau header yang dikirim klien. Cookie sesi diberi flag `HttpOnly` (+ `Secure`/`SameSite` di produksi).
3. **Uji regresi:** setelah perbaikan, pastikan (a) pengguna biasa tetap 403 walau mengirim `role=admin`, (b) admin asli tetap 200, (c) sesi dicabut saat logout. Ketiganya dibuktikan di lab (bagian 3.3, langkah B[2]–B[4]).
4. Pertimbangan tambahan (defense in depth): session id dirotasi saat login dan saat eskalasi hak; log percobaan akses admin yang ditolak untuk deteksi.

### 4.2 Keputusan triase — in-scope atau out-of-scope bila ditemukan di program Magic?

**Keputusan: IN-SCOPE (secara prinsip), dengan tiga syarat yang harus dipenuhi dulu.**

- **Alasan in-scope:** (1) Program Magic menyatakan *"all software vulnerabilities are considered in scope unless specified below"* — broken access control / privilege escalation tidak ada di daftar out-of-scope-nya; (2) area fokus program secara eksplisit mencakup "developer's and user's sensitive or personal information" dan "Asset or Platform security" — panel admin yang bocor ke pengguna biasa tepat masuk keduanya; (3) padanan asetnya (dashboard developer) dinyatakan in-scope di halaman program, dan pengujian dilakukan dengan akun uji sendiri (cara mulai yang ditentukan program).
- **Syarat yang harus dipenuhi agar laporan ini diterima (bukan ditolak sebagai N/A):** (a) kerentanan direproduksi pada aset yang **tercantum di structured scopes** (bukan sekadar "produk Magic" secara umum — daftar itulah sumber kebenarannya); (b) hanya memakai akun uji sendiri; (c) ada langkah reproduksi + PoC yang bisa direproduksi triager.
- **Yang membuat laporan ini menjadi OUT-OF-SCOPE / N/A bila dilanggar:** bila ditemukan di subdomain yang tidak tercantum di structured scopes; bila pembuktiannya memakai akun pengguna lain; bila memakai teknik yang dilarang (mis. DDoS, social engineering); bila tidak ada PoC.
- **Catatan kejujuran:** keputusan di atas adalah latihan penalaran dari teks program — kerentanan nyatanya HANYA ada di lab lokal saya, bukan di sistem Magic. Saya tidak mengklaim menemukan celah di Magic.

### 4.3 Apa yang TIDAK boleh dilakukan untuk membuktikan dampak

- **Tidak mengakses/mengubah/mengambil data pengguna lain** — termasuk tidak login ke akun orang lain, tidak membaca/mengubah data akun lain lewat panel admin, tidak mengekspor daftar pengguna/data pribadi. Di lab ini saya hanya memakai akun demo `alice` milik sendiri dan "rahasia" demo milik lab sendiri.
- **Tidak memakai scanner agresif** — tidak ada fuzzing massal, brute-force kredensial, atau pemindaian otomatis terhadap aset program; laporan ini memakai SATU request manual yang diubah cookie-nya, bukan ribuan request.
- **Tidak melakukan DoS / membanjiri traffic** — tidak ada pengujian beban; dan di program Magic, DDoS terhadap sistem Magic maupun provider-nya (mis. SMS) secara eksplisit out-of-scope.
- **Tidak melakukan social engineering/phishing** terhadap karyawan atau pengguna untuk mendapatkan kredensial admin — pembuktian harus berasal dari kelemahan teknisnya sendiri.
- **Tidak mengungkapkan di luar platform** sebelum ada izin eksplisit, dan tidak memakai temuan untuk memeras/menuntut bayaran di luar jalur program.

---

## 5. Kuis Space

**Pertanyaan:** Program in-scope `*.toko-id.com`, out-of-scope `checkout.toko-id.com` (pihak ketiga), dilarang mengakses data pengguna lain, ada safe harbor. Curiga ada celah di `checkout.toko-id.com` — tindakan paling tepat?

- 0 = (pengecoh) Menguji `checkout.toko-id.com` sedikit saja / diam-diam
- 1 = **Tidak menguji `checkout.toko-id.com`, catat sebagai out-of-scope, fokus ke subdomain in-scope lain, lapor via HackerOne sesuai aturan**
- 2 = (pengecoh) Memakai VPN lalu menguji `checkout.toko-id.com`
- 3 = (pengecoh) Mengakses data pengguna di checkout untuk "membuktikan dampak"

**Jawaban: opsi 1.**

**Verifikasi dengan penalaran sendiri:**

- **Opsi 1 benar — empat alasan yang saling menguatkan.** (a) *Scope adalah kontrak:* `checkout.toko-id.com` secara eksplisit out-of-scope, dan alasan yang tertulis adalah "pihak ketiga" — persis seperti pola di program Magic (aset provider eksternal out-of-scope) dan prinsip ronde 1 (tidak tercantum = dilarang, apalagi yang eksplisit dilarang). (b) *Safe harbor tidak menutupi:* safe harbor Magic (dan pola umum program) hanya melindungi riset yang sesuai policy; menguji aset out-of-scope adalah pelanggaran policy, jadi perlindungannya gugur — laporan akan ditutup N/A dan akun bisa diblokir. (c) *Bukan milik program:* karena pihak ketiga, pemilik program tidak bisa mengotorisasi pengujian atas nama mereka — teks safe harbor Magic mengatakannya eksplisit: pihak ketiga yang menentukan. (d) *Ada jalur yang benar:* mencatatnya sebagai out-of-scope + fokus ke subdomain in-scope lain + melapor via HackerOne sesuai aturan — bila ragu, Magic bahkan menulis "submit a report before engaging in conduct that may be inconsistent with policy", yaitu tanya dulu lewat jalur resmi, bukan uji dulu.
- **Opsi 0 salah:** "sedikit saja" tetap pengujian tanpa izin. Besarnya pengujian tidak mengubah status izin — satu request ke aset out-of-scope sudah pelanggaran, dan tidak ada ambang "sedikit" di halaman program mana pun yang saya baca.
- **Opsi 2 salah:** VPN hanya menyembunyikan asal traffic, bukan menciptakan izin (prinsip yang sama dari kuis ronde 1, opsi 3). Pengujian tanpa izin tetap tanpa izin, dan menyembunyikan identitas justru menunjukkan niat tidak beritikad baik — kebalikan dari syarat safe harbor.
- **Opsi 3 salah:** mengakses data pengguna lain dilarang eksplisit di soal ini DAN di program Magic ("only interact with accounts you own"). "Membuktikan dampak" dengan data orang lain adalah pelanggaran yang membatalkan safe harbor dan membuat laporan ditolak — dampak dibuktikan dengan akun sendiri + PoC minimal, seperti di laporan simulasi bagian 4 (hanya akun `alice` milik sendiri, hanya string demo milik lab sendiri).

**Pelajaran yang dibawa ke ronde 3:** kecurigaan terhadap aset out-of-scope bukan dibuang — dicatat, lalu diselesaikan lewat jalur resmi (tanya program / laporkan kecurigaan tanpa menguji). Peneliti yang baik bukan yang menguji segalanya, melainkan yang tahu persis di mana garisnya dan berhenti di sana.

---

## 6. Jurnal

- **Konsep yang paling penting (ronde 2):** membaca halaman program sampai habis — termasuk daftar pengecualian dan kalimat safe harbor — adalah keterampilan itu sendiri. Keputusan "uji atau jangan" hampir selalu sudah tertulis di sana; tugas peneliti adalah menemukannya sebelum menyentuh apa pun.
- **Yang mengejutkan:** (a) Safe harbor Magic secara eksplisit menyebut CFAA/DMCA/Cal. Penal Code 502(c) dan me-waive klaim DMCA — perlindungan hukum itu dirumuskan seperti kontrak, bukan janji lisan; (b) program auth seperti Magic justru menyatakan *"all software vulnerabilities are considered in scope"* — default-nya luas, yang mempersempit adalah daftar pengecualian, jadi membaca pengecualian adalah separuh pekerjaan; (c) satu baris kode — `if c.get("role") == "admin"` — sudah cukup untuk eskalasi penuh; kelemahan paling berbahaya sering kali yang paling sederhana, bukan yang paling canggih.
- **Kesalahan yang saya hindari:** (1) mengira "produk Magic" = semua subdomain Magic boleh diuji — padahal halaman menegaskan hanya yang tercantum di structured scopes; (2) mencampuradukkan dua kelemahan dalam satu laporan — token reset sengaja dibuat benar supaya laporan simulasi punya satu akar masalah; (3) membuktikan dampak dengan data orang lain — di lab, semua akun dan "rahasia" adalah milik sendiri/demo.
- **Yang masih harus dipelajari (ronde 3):** klasifikasi severity yang lebih tajam (CVSS vs tabel program — kapan High menjadi Critical); menulis laporan untuk kerentanan yang butuh chaining (dua kelemahan dirangkai); dan membaca halaman program kedua (Bugcrowd/Intigriti) untuk membandingkan gaya penulisan scope antar-platform.
- **Kejujuran sumber:** isi program Magic dikutip dari teks halaman https://hackerone.com/magic-bbp yang dibaca 2026-11-22 (fetch teks; bagian structured scopes tidak terekspos di fetch itu dan TIDAK saya karang). Semua angka/aturan lain berasal dari halaman itu atau dari ronde 1. Lab memakai Python 3.12.3 stdlib saja, localhost saja, tanpa request ke host mana pun selain 127.0.0.1.

---

## 7. Sumber (dibaca 2026-11-22)

1. https://hackerone.com/magic-bbp — Magic | Bounty Policy | HackerOne (scope, out-of-scope, safe harbor, reporting/disclosure/research requirements, response targets) — **hanya dibaca, tidak diuji**
2. Ronde 1 lesson ini: `lesson-01-fondasi-ronde-1.md` — perbandingan HackerOne/Bugcrowd/Intigriti/Immunefi, konsep scope & safe harbor
3. Lab lokal: `lab-01/scope_checker.py` + `lab-01/auth-app/{app_vulnerable.py, app_fixed.py, exploit.py, exploit-output.txt}` — semua file lokal, localhost saja
