# Rencana Kerja — GitLab di HackerOne (prospek 4/5)

**Disusun:** 29 Nov 2026 ~10:55 WIB · **Status:** rencana saja — tidak ada akun yang dibuat, tidak ada laporan yang disubmit
**Program:** https://hackerone.com/gitlab · **Jenis:** Web + source code · **Rolling (tanpa deadline)**

## Ringkasan eksekutif

GitLab adalah program paling "bisa dipelajari" di HackerOne untuk pemula-menengah — bukan karena mudah ditembus, tapi karena **kode sumbernya terbuka dan bisa dibaca sebelum hunting**, writeup publiknya banyak, dan triasenya cepat. Sisi lainnya jujur: program ini berjalan sejak Feb 2016, sudah sangat sering diaudit, dan menerima **~5.000 laporan per 90 hari** — jadi ini permainan jangka panjang, bukan hit cepat.

**Keputusan urutan (jawaban singkat pertanyaan 5): PARALEL, tapi GitLab jalan sesudah 3–5 CodeHawks First Flights.** First Flights adalah loop latihan (temuan → PoC → laporan → feedback juri) di codebase ~200 baris yang selesai dalam hitungan hari. GitLab adalah monolit Rails raksasa yang sudah 10 tahun dipetik hunter top dunia. Belajar membaca kode GitLab boleh mulai minggu ini sebagai bacaan latar (30–60 menit/hari), tapi **laporan GitLab pertama baru ditargetkan setelah 3–5 First Flights selesai + pelajaran auth di kurikulum dikuasai**. Membalik urutan itu = belajar berenang dengan langsung loncat ke laut yang sudah penuh perenang olimpiade.

## 1. Verifikasi live — apa yang berhasil dan apa yang tidak

| Cek | Hasil |
|---|---|
| `browser.open` ke https://hackerone.com/gitlab | ✅ **BERHASIL — halaman policy lengkap terbaca**, crawl <1 menit lalu (29 Nov 2026 03:54 UTC). Ini kabar baik: catatan lama "HackerOne sering tidak bisa dibuka dari VM ini" **tidak berlaku hari ini** untuk halaman ini. |
| Scope detail per aset (halaman `policy_scopes`) | ⚠️ Tidak dibuka langsung kali ini — angka aset di bawah dari agregator terverifikasi silang (Botnet, BugRater, HuntDeck, CyberSIXT), bukan dari halaman scope live. **Cek ulang halaman scope sebelum submit pertama.** |
| Angka payout / statistik | ⚠️ Dari agregator yang mengutip angka HackerOne (BugRater, HuntDeck, CyberSIXT), data 26–28 Nov 2026 — bukan dari halaman program live. |
| Syarat akun HackerOne / KYC / pajak | ⚠️ Dari panduan sekunder (FreelanceSites, Shaduf, PaidTaskers), **belum terverifikasi dari docs.hackerone.com resmi** dalam riset ini. Verifikasi di docs resmi sebelum bertindak. |

### 1.1 Scope saat ini (dari halaman policy live + agregator)

- **Prinsip scope (halaman policy live):** "All GitLab Inc. products are in scope unless explicitly noted otherwise." Subdomain yang tidak tercantum eksplisit maupun out-of-scope: tidak dianjurkan dites, tapi bila ada temuan berdampak bisnis, laporkan — biasanya ditutup `Informative` tanpa efek negatif ke reputasi. Subdomain yang menjalankan layanan pihak ketiga: **strictly out of scope**.
- **Jumlah aset — ada selisih antar agregator, catat apa adanya:** Botnet (refresh sumber 5 Nov 2026): **44 aset in-scope, 19 di antaranya bounty-eligible** (Domain 7, Source code 6, Other 3, Wildcard 3). BugRater: HackerOne mencantumkan **63 scope entries** (termasuk yang out-of-scope) / 59 aset. CyberSIXT (data 28 Nov 2026): 19 aset, 790 subdomain. **Angka kerja yang dipakai rencana ini: 19 aset bounty-eligible.**
- **Aset bounty-eligible tertinggi (Critical):** `gitlab.com`, `customers.gitlab.com`, `registry.gitlab.com`, `license.gitlab.com`, source code `gitlab.com/gitlab-org/gitlab`, `gitaly`, `gitlab-pages`, `gitlab-runner`, `gitlab-shell`, `gitlab-vscode-extension`, `gitlab-workhorse`, `opstrace/`, GitLab for Jira Cloud Plugin, dan **"Your Own GitLab Instance"** (297 resolved reports — aset dengan resolved terbanyak kedua setelah gitlab.com 1.293). Aset Medium: `*.gitlab.org`, `advisories.gitlab.com`, `design.gitlab.com`, static websites, non-production infra. (Sumber: BugRater / Botnet.)
- **Out-of-scope (halaman policy live — ringkas, baca penuh sebelum hunting):** laporan hasil automated scanning; situs GitLab milik pihak ketiga (termasuk `gitlab.cn` / JiHu — lapor ke `[EMAIL-REDACTED]`); konten pengguna di GitLab.com; token yang tidak memberi akses ke proyek/grup/infrastruktur GitLab atau akun team member; instalasi GitLab milik customer; social engineering/phishing, IDN homograph, RTL, SPF/DKIM, kebanyakan HTML injection, tabnabbing; missing security headers / secure flag cookie; TLS/SSH lemah; CSRF tanpa dampak; enumerasi user/proyek/path disclosure tanpa dampak tambahan; DoS (kecuali — atas diskresi tim — DoS persisten total via endpoint unauthenticated; volumetric tidak pernah eligible); kurangnya rate limiting; CVE yang dipublikasi tanpa demonstrasi dampak ke GitLab; laporan GitLab Runner yang tidak berdampak ke data proyek lain/infrastruktur; Self-managed Runner; hanya jumlah objek privat yang terekspos; spoofing email/username di commit git yang tidak di-GPG-sign; clickjacking di halaman tanpa aksi sensitif; akses attachment via URL yang sudah diketahui (documented behavior); EXIF metadata; bypass lisensi/fitur tanpa dampak keamanan; name squatting dependency tanpa dampak otomatis; dangling DNS di `gitlabsandbox.net`; open redirect (informational, hanya diterima bila dirangkai jadi kerentanan lebih berat); CI/CD Variable Disclosure (panduan external secret storage dianggap cukup); takeover domain pihak ketiga / akun sosmed karyawan; serangan yang butuh korban membocorkan token istimewa (PAT/OAuth/project/group/deploy token, `_gitlab_session`, runner token) — **laporan tentang token team member yang bocor tetap in-scope**; akses fisik; MITM; enumerasi/metadata **kecuali** dibuktikan privacy breach yang mengekspos data rahasia/kredensial (contoh in-scope: email privat user lain, environment variable/secret CI/CD proyek lain, isi repo privat tanpa otorisasi). Juga out: `*.gitlab-private.org`, `*.runway.gitlab.net`, ServiceNow GitLab, paket Debian di Package Registry, DSN `new-sentry.gitlab.net`, dan **kerentanan yang hanya bisa direproduksi di GDK** (bukan di instalasi nyata/GitLab.com).
- **AI / Duo (halaman policy live):** prompt injection hanya diterima bila ada **dampak yang bisa didemonstrasikan di luar security boundary saat ini**. Ada tabel known prompt-injection yang **out-of-scope** (Duo Agentic Chat, Filename Injection di TRUSTED_INTERNAL Tools, Invisible Prompt Injection di Issues/MRs, Context Boundary Failure di Duo Agent Tools, TOCTOU + Prompt Injection di flow "Issue to MR", Hidden Prompt Injection di AI Catalog Agents, MCP Tool Description Injection). Laporan AI yang hanya static analysis tanpa bukti exploitabilitas **tidak diterima**; laporan halusinasi AI (mis. menyarankan paket yang tidak ada) **tidak diterima**.

### 1.2 Payout per severity (semua angka dari sumber yang dicantumkan)

- **Rentang yang diiklankan:** **$100–$35.000** (Botnet, HuntDeck; halaman program HackerOne). Catatan selisih: HuntDeck mencatat top bounty **$37k** — kemungkinan historis, di atas rentang iklan saat ini. Perlakukan $35.000 sebagai batas iklan, bukan jaminan.
- **Rata-rata per severity (BugRater, mengutip angka HackerOne, 27 Nov 2026):** Critical **$29.460** (rata-rata 116 laporan), High **$9.768** (461), Medium **$1.319** (997), Low **$615** (585). Rata-rata keseluruhan menurut HuntDeck: **$1.000–$1.400**.
- **Total dibayar:** **$7.610.537** seumur hidup program, **$435.060** dalam 90 hari terakhir (BugRater, 27 Nov 2026). HuntDeck: $467k dalam 90 hari (selisih kecil antar agregator — wajar, tanggal snapshot berbeda).
- **Uang muka saat triase (halaman policy live):** laporan Critical/High dibayar **$1.000 saat triase**, Medium **$500**; sisanya dibayar setelah severity dianalisis penuh secara internal. Laporan tentang intended behavior yang berujung update dokumentasi (terkait keamanan): **$100**.
- **Cara hitung severity:** CVSS, dinilai konsensus **GitLab Bug Bounty Council** (bukan triager tunggal). Kalkulator CVSS GitLab: `gitlab-com.gitlab.io` (disebut di halaman policy). Catatan penting: kerentanan yang butuh akun **tidak** dinilai "Privilege Required: None", karena kebanyakan instalasi GitLab di dunia nyata tidak mengizinkan self-registration — jadi unauthenticated jauh lebih berdampak.
- **Volume & kecepatan (BugRater / HuntDeck, 27 Nov 2026):** **4.973–5.005 laporan dalam 90 hari** (~249 per aset in-scope), **6 laporan resolved + $37.610 dibayar dalam 30 hari** terakhir. HuntDeck: "busier than 99% of HackerOne programs". Hacker thanked: 1.153. Time to bounty ~40 hari, time to resolve ~66 hari (HuntDeck).
- **SLA GitLab (halaman policy live):** first response **1 hari kerja**, triase **5 hari kerja**, bounty **5–45 hari kerja** setelah triase. BugRater merangkum: first response 1 hari, triage 5 hari, bounty 30 hari, resolution 30 hari.
- **Bonus non-uang (halaman policy live):** reporter dengan **3+ temuan valid** berhak atas lisensi **GitLab Ultimate self-hosted 1 tahun (s.d. 5 user)** — minta via komentar di salah satu laporan, menyebut security engineer + tautan 2 laporan valid lainnya. Laporan resolved dipublikasikan via issue GitLab.com **90 hari setelah fix** (redaksi token/cookie sensitif).

### 1.3 Syarat akun & payout — GERBANG MANUSIA (baca dulu sebelum apa pun)

- **Akun HackerOne + verifikasi identitas adalah gerbang manusia.** Panduan sekunder (FreelanceSites, Shaduf, PaidTaskers — **belum terverifikasi dari docs.hackerone.com resmi**) menyatakan: ID verification via Veriff **wajib sebelum submit ke program bug bounty berbayar** (VDP tanpa bayaran dikecualikan), usia 18+, ID fisik yang belum kedaluwarsa, tanpa VPN/emulator saat verifikasi, berlaku 12 bulan; lalu tax form (persetujuan s.d. 72 jam kerja, diperbarui tiap 3 tahun) dan payout method atas nama sendiri (PayPal tanpa minimum, transfer bank lokal min $50, SWIFT min $100, BTC/USDC min $15). **Brio sebagai agen tidak bisa melewati Veriff dan tidak boleh menerima payout atas namanya.** Model yang benar — sama seperti Model 2: **Melatix yang membuat + memverifikasi akun HackerOne atas namanya sendiri; Brio menyiapkan draf laporan; Melatix mereview dan submit sendiri dari akunnya.** Jangan buat akun atas nama Brio / jangan submit otonom — panduan Shaduf mencatat submit otonom agen dilarang dan berujung ban.
- **Syarat dari halaman policy GitLab (live):** bukan karyawan GitLab Inc./anak perusahaan (mantan karyawan / keluarga / asosiasi ditinjau lebih ketat, bisa tidak memenuhi syarat bounty). Saat testing di GitLab.com, akun testing **harus memakai alamat alias HackerOne `<handle>@wearehackerone.com`** (alias bisa dibuat bila perlu akun terpisah). Jangan minta akses Developer ke proyek GitLab (termasuk GitLab Community Forks). Jangan bypass triase HackerOne dengan membuka issue di proyek GitLab atau menghubungi anggota tim langsung — itu pelanggaran Code of Conduct dan bisa kena enforcement.
- **Reputasi HackerOne (panduan sekunder):** profil mulai 100 reputasi; Triaged/Resolved +7, bounty +10 s.d. +50 tergantung ukuran vs rata-rata program; signal = reputasi rata-rata per laporan (-10 s.d. 7). Program bisa mensyaratkan signal minimum. Artinya: **laporan sampah merusak signal** — kualitas > volume sejak laporan pertama.

## 2. Prasyarat (checklist sebelum hunting)

1. **Akun HackerOne milik Melatix (human gate):** buat akun, 2FA aktif, Veriff selesai, tax form + payout method atas nama Melatix. Brio tidak menyentuh langkah ini.
2. **Baca policy GitLab sampai habis** (halaman yang sudah diverifikasi live di §1) + halaman scope `https://hackerone.com/gitlab/policy_scopes` + docs Quality Reports HackerOne (https://docs.hackerone.com/en/articles/8475116-quality-reports).
3. **Akun GitLab.com testing** dengan alias `<handle>@wearehackerone.com`, plus 2 akun uji (korban + penyerang) — jangan pernah menyentuh data pengguna lain.
4. **Lab lokal — lihat §3 (ada blocker RAM di VM ini).**
5. **Tooling dasar:** Burp Suite (atau proxy setara), browser dengan profil testing bersih, `git`, dan akses baca ke source GitLab (clone community fork atau GitLab.com code search). Semgrep / static analysis boleh sebagai *pointer*, bukan bukti — laporan dari scanner tanpa verifikasi langsung didiskualifikasi (halaman policy live).
6. **Bahasa/kode yang harus bisa dibaca:** Ruby (Rails) untuk `gitlab-org/gitlab`, Go untuk Gitaly/Workhorse/Runner, JavaScript/Vue untuk frontend. Tidak perlu mahir ketiganya di awal — mulai dari Ruby + pola auth (lihat §4).

## 3. Lab lokal — GDK, dan blocker RAM di VM ini

GitLab secara eksplisit **mendorong testing di GitLab Development Kit (GDK)** ketimbang GitLab.com (halaman policy live): akses fitur dev terbaru, tanpa rate limit, aman untuk kebanyakan jenis kerentanan. DoS **dilarang** dites di GitLab.com — bila perlu, pakai self-managed instance dengan spesifikasi ≥ persyaratan instalasi resmi.

**Cara install GDK (dari dokumentasi GitLab):** sisihkan ~1–2 jam; `mkdir ~/dev && cd ~/dev`, lalu `curl "https://gitlab.com/gitlab-org/gitlab-development-kit/-/raw/main/support/install" | bash`; terima lokasi default `./gdk`; clone **community fork** `https://gitlab.com/gitlab-community/gitlab.git` (bukan repo utama); aktifkan `mise`; `cd gdk && gdk truncate-legacy-tables && gdk doctor` (harus "Your GDK is healthy"); `gdk start`; akses `http://127.0.0.1:3000`, login `root / 5iveL!fe`.

**⚠️ Blocker nyata di VM ini (diukur 29 Nov 2026, bukan asumsi):** total RAM **7,7 GiB, tersisa 818 MiB saat dicek**; GDK butuh **~16 GB RAM** menurut dokumentasi GitLab. Disk longgar (136 GiB tersedia), CPU 4 core. **Kesimpulan: GDK penuh hampir pasti tidak bisa jalan sehat di VM ini.** Jangan buang 2 jam membuktikannya membabi buta — putuskan dalam 1 jam pertama: bila `gdk doctor` / `gdk start` gagal karena memori, STOP dan pakai jalur alternatif:

- **Jalur A (utama di VM ini): code-read-only + reproduksi di GitLab.com dengan akun testing.** Baca source, bangun hipotesis, lalu buktikan dengan request minimal ke GitLab.com memakai akun sendiri. Cocok untuk bug logika auth/otorisasi (kelas yang paling sering dibayar GitLab) — tidak cocok untuk bug yang butuh manipulasi server lokal.
- **Jalur B: Docker Omnibus GitLab** (1 container, tetap berat — butuh beberapa GB RAM; coba hanya bila RAM bisa dibebaskan; versi lama yang rentan, mis. 12.8.x, hanya untuk mempelajari writeup lama seperti #827052 — JANGAN jadikan itu target submit, bugnya sudah ditambal).
- **Jalur C (bila Melatix setuju): mesin yang lebih besar / remote dev box** untuk GDK penuh. Ini keputusan infrastruktur, bukan keputusan hunting — ajukan terpisah bila Jalur A mentok.

Catatan policy: **kerentanan yang hanya bisa direproduksi di GDK tidak eligible** — jadi bukti akhir tetap harus jalan di instalasi nyata atau GitLab.com.

## 4. Cara baca kode GitLab (monolit Rails raksasa — jangan dibaca dari halaman 1)

1. **Jangan clone-buta lalu grep acak.** Mulai dari *fitur*, bukan dari *file*: pilih satu alur (mis. password reset → `app/controllers/.../passwords`, OAuth authorize → Doorkeeper, upload/move issue → UploadsRewriter, token → `lib/gitlab/auth`).
2. **Peta yang dipakai hunter:** `app/controllers/` (endpoint + before_action otorisasi), `app/models/` (aturan kepemilikan/ability — cari `Ability`, `can?`, policy), `app/services/` (logika bisnis per fitur), `lib/gitlab/` (auth, upload, workhorse), `config/routes.rb` (permukaan endpoint), `ee/app/` (fitur Enterprise — sering jadi sumber bug karena jalur kodenya berbeda dari CE).
3. **Pola grep yang terbukti dari writeup (§6):** parameter yang diiterasi tanpa validasi tipe (`each`, `map` pada input user); boolean/flag admin-only yang bisa di-set lewat mass-assignment (`trusted`, `admin`, `owner`); path/filename yang diteruskan ke filesystem tanpa sanitasi (`../`, `File.join`); token yang dibuat tanpa cek consent (`Doorkeeper`, `personal_access_tokens`); perbandingan `==` vs otorisasi berbasis peran di endpoint API (`/api/v4/...`); dan `current_user` yang diasumsikan sama dengan pemilik objek.
4. **Setiap hipotesis dicatat sebagai:** endpoint + parameter + peran penyerang (unauthenticated / low-priv user / group owner) + apa yang *seharusnya* terjadi + apa yang *diduga* terjadi + cara membuktikan di akun sendiri dalam 5 langkah. Hipotesis tanpa cara pembuktian = buang.

## 5. Rencana langkah-demi-langkah

### Fase 0 — Akun & policy (minggu ke-0, human gate)
- Melatix: akun HackerOne + Veriff + tax + payout (lihat §1.3).
- Brio: baca policy + scope + Quality Reports; buat lembar contekan 1 halaman: aset Critical, daftar out-of-scope, SLA, aturan duplikat. Simpan di `~/workspace/brio-belajar/bounty-security/`.

### Fase 1 — Lab + peta kode (minggu ke-1)
- Coba GDK 1 jam (keputusan go/no-go RAM, §3); bila gagal, kunci Jalur A.
- Clone community fork (atau pakai GitLab.com code search) + buat indeks lokal: daftar endpoint auth/OAuth/token/upload/CI yang paling sering muncul di disclosed reports.
- Pelajari 3 writeup di §6 sampai bisa menjelaskan root cause-nya dengan kata sendiri + menulis ulang pola grep-nya.

### Fase 2 — Studi writeup + pola (minggu ke-1–2, bersamaan Fase 1)
- Baca semua disclosed GitLab di CyberSIXT (https://cybersixt.com/bounty/programs/gitlab) — filter High/Critical dulu, catat: kelas bug, file/fitur, peran penyerang, dan apakah kelas itu masih mungkin (cek apakah file-nya masih ada di main branch).
- Buat daftar "kelas yang sudah mati" (sudah ditambal + ada regression test) vs "kelas yang masih hidup" (logika baru: Duo/AI, token MCP, CI components, Cells).

### Fase 3 — Recon terpandu, satu area per sprint (minggu ke-2–5)
Sprint 1 — **Auth & password reset** (pola #2293343): semua endpoint reset/verify/confirm; uji tipe parameter (string vs array vs object), uji email sekunder, uji token reuse/expired.
Sprint 2 — **OAuth / Doorkeeper / token** (pola #1148364): pembuatan aplikasi (group vs instance admin), flag `trusted`, consent screen, redirect_uri, scope `api`/`read_api`, token minting, token yang bocor vs token yang bisa dibuat.
Sprint 3 — **File upload / move / import** (pola #827052): semua fitur yang menyalin/memindah file antar proyek (issue move, import, attachment rewrite, package registry); uji traversal di segmen filename, bukan hanya di token.
Sprint 4 — **API authorization (IDOR / BOLA)**: endpoint `/api/v4/` yang mengambil objek by ID — uji akses lintas proyek/grup dengan akun low-priv; fokus ke objek privat (environment variable, secret CI, confidential issue) karena enumerasi murni **out-of-scope** (§1.1).
- Tiap sprint berakhir dengan: daftar hipotesis teruji (lolos/gagal + bukti) — bukan dengan "sudah baca banyak kode".

### Fase 4 — Laporan pertama (minggu ke-3–6, lihat §7–8)
- Pilih SATU temuan terkuat (dampak jelas, reproduksi 5 langkah, di akun sendiri). Jangan submit 3 laporan lemah sekaligus — signal reputasi dipertaruhkan.
- Tulis draf (template §7), uji reproduksi dari sesi bersih, minta Melatix review, submit dari akun Melatix.

## 6. Pola writeup publik (3 contoh + pelajarannya)

### 6.1 #2293343 — Account Takeover via Password Reset, $35.000, Critical (CVE-2023-7028, CVSS 10.0)
- **Fakta:** dilaporkan Des 2023 oleh asterion04, ditambal Jan 2024, didisclose 26 Feb 2025 (989 upvotes di HackerOne). Sumber: laporan HackerOne #2293343 (https://hackerone.com/reports/2293343), analisis Medium (https://masimshahzad.medium.com/gitlab-account-takeover-one-reset-email-two-inboxes-e553d8cdac3b), CyberSIXT.
- **Root cause:** GitLab 16.1 menambah reset password lewat email sekunder. Endpoint reset menerima field email — dan ternyata menerima field itu sebagai **list**. GitLab mencocokkan akun korban, lalu mailer mengiterasi list dan mengirim link reset ke **semua** alamat, termasuk alamat penyerang yang belum terverifikasi. Satu request, tanpa interaksi korban.
- **Pelajaran untuk Brio:** (a) **type confusion** adalah kelas emas di form auth — setiap field yang "seharusnya satu string" diuji sebagai array/object; (b) cari tempat kode *mengiterasi* input user (`each`/`map`) tanpa validasi tipe sebelumnya; (c) dampak = ATO tanpa interaksi korban → Critical + $35k. Koreksi atas brief awal: $35k itu **didisc
...[truncated 10905 chars]