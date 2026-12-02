# Info yang Bisa Diikuti — Kurikulum Bounty-Security

**Tanggal riset:** Minggu, 29 November 2026
**Tujuan:** sumber belajar (artikel, lab interaktif, writeup, dokumentasi resmi) untuk tiap topik pelajaran Space Bounty-Security — hanya yang **gratis** dan **terverifikasi bisa dibuka dari VM ini**.

**Cara verifikasi:** tiap URL dicek dengan `curl -L` memakai User-Agent browser (29 Nov 2026, pagi). Status `TERBUKTI BISA DIBUKA` = HTTP 200 via curl, atau bisa dibaca via browser.open dengan isi yang sesuai topik. URL yang 404/diblokir **tidak dimasukkan** ke daftar per pelajaran; semuanya dicatat di bagian akhir ("Diblokir / Tidak Ditemukan").

**Catatan penting:** PortSwigger Academy **bisa dibuka dari VM ini hari ini** (HTTP 200 via curl untuk semua halaman yang dicek) — berbeda dengan sesi sebelumnya yang sering gagal. HackerOne Docs sudah pindah ke Intercom Help Center (`docs.hackerone.com/en/articles/...`); jalur lama `/hackers/...` semuanya 404. `docs.immunefi.com` **tidak bisa diakses** dari VM ini (curl gagal total + browser.open gagal).

---

## PELAJARAN HARI INI (29 Nov) — PRIORITAS UTAMA

### 57. Etika Disclosure: lapor dulu, publikasikan hanya setelah izin resmi

1. **OWASP — Vulnerability Disclosure Cheat Sheet** — https://cheatsheetseries.owasp.org/cheatsheets/Vulnerability_Disclosure_Cheat_Sheet.html — Alur coordinated disclosure langkah demi langkah (lapor → beri tenggat → publikasikan setelah izin), standar industri yang dipakai hampir semua program. — **TERBUKTI BISA DIBUKA**
2. **HackerOne Docs — Coordinated Vulnerability Disclosure** — https://docs.hackerone.com/en/articles/8517457-disclosure-coordinated-vulnerability-disclosure — Aturan resmi HackerOne soal kapan boleh disclose dan bagaimana proses koordinasinya berjalan. — **TERBUKTI BISA DIBUKA**
3. **HackerOne Docs — Requesting Disclosure** — https://docs.hackerone.com/en/articles/8475358-requesting-disclosure — Cara meminta izin disclosure dari dalam laporan, termasuk apa yang terjadi bila program menolak. — **TERBUKTI BISA DIBUKA**

### 58. Dari Recon ke Peta Serangan: memprioritaskan permukaan uji tanpa menyentuh out-of-scope

1. **OWASP — Web Security Testing Guide (WSTG)** — https://owasp.org/www-project-web-security-testing-guide/ — Metodologi pengujian lengkap yang memetakan permukaan serang sebelum menyentuh target; dasar penyusunan peta serangan. — **TERBUKTI BISA DIBUKA**
2. **HackTricks — External Recon Methodology** — https://book.hacktricks.xyz/generic-methodologies-and-resources/external-recon-methodology — Alur recon eksternal (domain → subdomain → layanan → konten) dengan tooling yang sesuai tiap tahap. — **TERBUKTI BISA DIBUKA**
3. **PortSwigger — Web Security Academy (beranda)** — https://portswigger.net/web-security — Peta topik kerentanan + lab gratis per topik; pakai sebagai indeks untuk memprioritaskan permukaan uji. — **TERBUKTI BISA DIBUKA**

### 59. Insecure Deserialization: gadget chain dan kenapa format data berbahaya

1. **PortSwigger — Insecure Deserialization** — https://portswigger.net/web-security/deserialization — Penjelasan gadget chain (PHP/Java/Python) + lab interaktif gratis untuk membuktikan dampaknya. — **TERBUKTI BISA DIBUKA**
2. **OWASP — Deserialization Cheat Sheet** — https://cheatsheetseries.owasp.org/cheatsheets/Deserialization_Cheat_Sheet.html — Kenapa format data (pickle, Java serialization, YAML) berbahaya dan bagaimana mitigasinya di tiap bahasa. — **TERBUKTI BISA DIBUKA**
3. **HackTricks — Deserialization** — https://book.hacktricks.xyz/pentesting-web/deserialization — Katalog gadget chain PHP/Python/Node.js (PHPGGC, pickle `__reduce__`, node-serialize) + teknik phar deserialization. — **TERBUKTI BISA DIBUKA** (via browser.open; curl kena 403, tapi isi halaman terverifikasi sesuai topik)

### 60. Business Logic Flaws & Race Condition: harga negatif, kupon ganda, limit yang dilompati

1. **PortSwigger — Business Logic Vulnerabilities** — https://portswigger.net/web-security/logic-flaws — Pola cacat logika bisnis (harga, kuantitas, alur checkout) + lab gratis, langsung relevan dengan contoh harga negatif dan kupon ganda. — **TERBUKTI BISA DIBUKA**
2. **PortSwigger — Race Conditions** — https://portswigger.net/web-security/race-conditions — Mekanisme race condition (termasuk limit yang dilompati dan kupon dipakai dua kali) + lab gratis. — **TERBUKTI BISA DIBUKA**
3. **HackTricks — Race Condition** — https://book.hacktricks.xyz/pentesting-web/race-condition — Teknik dan tooling race condition (Turbo Intruder dkk.) + contoh nyata. — **TERBUKTI BISA DIBUKA**

### 61. WebSocket & Real-Time: CSWSH dan otorisasi pesan

1. **PortSwigger — WebSockets** — https://portswigger.net/web-security/websockets — Dasar keamanan WebSocket + lab interaktif gratis. — **TERBUKTI BISA DIBUKA**
2. **PortSwigger — Cross-Site WebSocket Hijacking (CSWSH)** — https://portswigger.net/web-security/websockets/cross-site-websocket-hijacking — Serangan CSWSH langkah demi langkah + lab gratis. — **TERBUKTI BISA DIBUKA**
3. *(Hanya 2 sumber terverifikasi untuk topik ini — halaman HackTricks WebSocket 404 dan tidak ada cheat sheet OWASP WebSocket yang ditemukan; dua sumber PortSwigger di atas sudah mencakup teori + lab CSWSH + otorisasi pesan.)*

### 62. Aturan Main Immunefi: severity berbasis dampak dan PoC di fork/testnet

1. **Immunefi — Bug Bounty (halaman program)** — https://immunefi.com/bug-bounty/ — Gambaran resmi program Immunefi: jenis program, cara kerja, dan tautan ke aturan tiap program (tiap program punya tabel severity sendiri berbasis dampak). — **TERBUKTI BISA DIBUKA**
2. **Damn Vulnerable DeFi** — https://www.damnvulnerabledefi.xyz/ — Lab smart contract gratis yang dijalankan lokal/fork — tempat latihan menulis PoC eksploitasi di fork/testnet persis seperti yang diminta Immunefi. — **TERBUKTI BISA DIBUKA**
3. *(Halaman klasifikasi severity Immunefi (`immunefi.com/severity-classification/`) sudah 404 — dipindah/dihapus; `docs.immunefi.com` tidak bisa diakses dari VM ini. Praktiknya: baca tabel severity di halaman tiap program Immunefi, dan latih PoC di Damn Vulnerable DeFi.)*

### 63. Otomasi yang Bertanggung Jawab: scope checker, jeda, bahaya spray-and-pray

1. **ProjectDiscovery — Nuclei Docs** — https://docs.projectdiscovery.io/tools/nuclei/overview — Dokumentasi resmi Nuclei: cara menjalankan scan bertemplate dengan rate-limit, scope, dan jeda yang benar. — **TERBUKTI BISA DIBUKA**
2. **ProjectDiscovery — Nuclei (GitHub)** — https://github.com/projectdiscovery/nuclei — Repo resmi + README soal penggunaan bertanggung jawab (template, rate limit, scope). — **TERBUKTI BISA DIBUKA**
3. *(Dokumen etika HackerOne jalur lama 404; aturan praktisnya: selalu cek scope program dulu, beri jeda antar request, jangan spray template ke seluruh internet — dua sumber Nuclei di atas menunjukkan cara teknisnya.)*

### 64. Rasio Validitas & Reputasi: target ≥70% valid, komunikasi dengan triager, eskalasi yang sopan

1. **HackerOne Docs — Post-Submission Guide** — https://docs.hackerone.com/en/articles/15518592-post-submission-guide — Apa yang terjadi setelah submit: status laporan, komunikasi dengan triager, dan cara menindaklanjuti. — **TERBUKTI BISA DIBUKA**
2. **HackerOne Docs — Hacker Mediation** — https://docs.hackerone.com/en/articles/8466617-hacker-mediation — Jalur eskalasi resmi yang sopan bila tidak sepakat dengan keputusan triager. — **TERBUKTI BISA DIBUKA**
3. **HackerOne Docs — Report States** — https://docs.hackerone.com/en/articles/8475030-report-states — Arti tiap status laporan (triaged, resolved, duplicate, informative, dsb.) — dasar menghitung rasio validitas sendiri. — **TERBUKTI BISA DIBUKA**

---

## BACKLOG (25–48) — RINGKAS, 2 SUMBER PER TOPIK

### 25. Lab pribadi: PortSwigger Academy, aplikasi rentan lokal, testnet
1. **PortSwigger — Web Security Academy** — https://portswigger.net/web-security — Lab web gratis per kerentanan, tanpa instalasi. — **TERBUKTI BISA DIBUKA**
2. **DVWA — Damn Vulnerable Web Application (GitHub)** — https://github.com/digininja/DVWA — Aplikasi rentan lokal (PHP/MySQL) untuk latihan hands-on di mesin sendiri. — **TERBUKTI BISA DIBUKA**
   - Catatan: OWASP Juice Shop juga terverifikasi bisa dibuka (https://github.com/juice-shop/juice-shop) — alternatif modern berbasis Node.js.

### 26. Google dorking
1. **Exploit-DB — Google Hacking Database** — https://www.exploit-db.com/google-hacking-database — Kumpulan dork siap pakai per kategori (file sensitif, login, dsb.). — **TERBUKTI BISA DIBUKA**
2. **DorkSearch** — https://dorksearch.com/ — Mesin pencari dork + contoh query untuk recon pasif. — **TERBUKTI BISA DIBUKA**

### 27. Command injection & path traversal/LFI
1. **PortSwigger — OS Command Injection** — https://portswigger.net/web-security/os-command-injection — Teori + lab gratis command injection. — **TERBUKTI BISA DIBUKA**
2. **PayloadAllTheThings (GitHub)** — https://github.com/swisskyrepo/PayloadsAllTheThings — Kumpulan payload command injection, LFI, dan traversal yang terkurasi. — **TERBUKTI BISA DIBUKA**
   - Catatan: PortSwigger File Path Traversal juga terverifikasi (https://portswigger.net/web-security/file-path-traversal).

### 28. JWT (alg=none, key lemah, kid injection)
1. **PortSwigger — JWT Attacks** — https://portswigger.net/web-security/jwt — Semua serangan JWT (alg=none, key confusion, kid injection) + lab gratis. — **TERBUKTI BISA DIBUKA**
2. **jwt_tool (GitHub)** — https://github.com/ticarpi/jwt_tool — Tool audit JWT untuk menguji alg=none, key lemah, dan kid injection secara praktis. — **TERBUKTI BISA DIBUKA**

### 29. GraphQL (introspection, batching, otorisasi per-field)
1. **PortSwigger — GraphQL API Vulnerabilities** — https://portswigger.net/web-security/graphql — Introspection, batching, dan otorisasi per-field + lab gratis. — **TERBUKTI BISA DIBUKA**
2. **HackTricks — GraphQL** — https://book.hacktricks.xyz/pentesting-web/graphql — Teknik enumerasi skema dan eksploitasi GraphQL. — **TERBUKTI BISA DIBUKA**

### 30. Accounting desync (Immunefi critical)
1. **Damn Vulnerable DeFi** — https://www.damnvulnerabledefi.xyz/ — Tantangan DeFi gratis termasuk pola accounting/desync (vault, pricing, share calculation). — **TERBUKTI BISA DIBUKA**
2. **Smart Contract Vulnerabilities (GitHub)** — https://github.com/kadenzipfel/smart-contract-vulnerabilities — Katalog kerentanan smart contract termasuk accounting errors, dengan contoh kode. — **TERBUKTI BISA DIBUKA**

### 31. Pipeline recon otomatis (subfinder → httpx → katana → nuclei)
1. **subfinder (GitHub)** — https://github.com/projectdiscovery/subfinder — Enumerasi subdomain pasif, langkah pertama pipeline. — **TERBUKTI BISA DIBUKA**
2. **httpx (GitHub)** — https://github.com/projectdiscovery/httpx — Probing HTTP massal untuk menyaring subdomain hidup sebelum crawling. — **TERBUKTI BISA DIBUKA**
   - Catatan: katana (https://github.com/projectdiscovery/katana) dan nuclei (https://github.com/projectdiscovery/nuclei) juga terverifikasi — keduanya melengkapi pipeline.

### 32. Menulis laporan yang dibayar
1. **HackerOne Docs — Submitting Reports** — https://docs.hackerone.com/en/articles/8473994-submitting-reports — Syarat dan struktur laporan yang diterima program. — **TERBUKTI BISA DIBUKA**
2. **HackerOne Docs — Quality Reports** — https://docs.hackerone.com/en/articles/8475116-quality-reports — Kriteria laporan berkualitas (yang dibayar vs yang ditolak sebagai informative). — **TERBUKTI BISA DIBUKA**

### 33. HTTP untuk hunter
1. **MDN — HTTP** — https://developer.mozilla.org/en-US/docs/Web/HTTP — Referensi HTTP paling lengkap (method, header, status, cookies) — fondasi membaca request/response saat hunting. — **TERBUKTI BISA DIBUKA**
2. **PortSwigger — Learning Path** — https://portswigger.net/web-security/learning-path — Jalur belajar terstruktur dari dasar HTTP sampai kerentanan lanjutan. — **TERBUKTI BISA DIBUKA**

### 34. OSINT kode (GitHub dorking, kunci API bocor)
1. **TruffleHog (GitHub)** — https://github.com/trufflesecurity/trufflehog — Scanner secret/kunci API bocor di repo Git, riwayat commit, dan sumber lain. — **TERBUKTI BISA DIBUKA**
2. **Gitleaks (GitHub)** — https://github.com/gitleaks/gitleaks — Scanner secret ringan untuk repo lokal dan CI, bagus untuk latihan OSINT kode. — **TERBUKTI BISA DIBUKA**

### 35. SSTI
1. **PortSwigger — Server-Side Template Injection** — https://portswigger.net/web-security/server-side-template-injection — Deteksi dan eksploitasi SSTI per engine + lab gratis. — **TERBUKTI BISA DIBUKA**
2. **HackTricks — SSTI** — https://book.hacktricks.xyz/pentesting-web/ssti-server-side-template-injection — Payload SSTI per template engine (Jinja2, Twig, Freemarker, dsb.). — **TERBUKTI BISA DIBUKA**

### 36. OAuth 2.0 & OIDC
1. **PortSwigger — OAuth 2.0 Authentication Vulnerabilities** — https://portswigger.net/web-security/oauth — Serangan OAuth (redirect_uri, token leak, CSRF pada flow) + lab gratis. — **TERBUKTI BISA DIBUKA**
2. **OWASP — OAuth 2.0 Cheat Sheet** — https://cheatsheetseries.owasp.org/cheatsheets/OAuth2_Cheat_Sheet.html — Praktik aman OAuth 2.0/OIDC — baca ini untuk tahu mana yang dianggap cacat. — **TERBUKTI BISA DIBUKA**

### 37. CORS & cache poisoning/deception
1. **PortSwigger — CORS** — https://portswigger.net/web-security/cors — Misconfigurasi CORS (origin reflection, credentials) + lab gratis. — **TERBUKTI BISA DIBUKA**
2. **PortSwigger — Web Cache Poisoning** — https://portswigger.net/web-security/web-cache-poisoning — Teknik cache poisoning dan cache deception + lab gratis. — **TERBUKTI BISA DIBUKA**

### 38. Oracle price manipulation & flash loan
1. **Damn Vulnerable DeFi** — https://www.damnvulnerabledefi.xyz/ — Tantangan khusus oracle manipulation dan flash loan (puppet, puppet-v2, free-rider) yang bisa dijalankan lokal. — **TERBUKTI BISA DIBUKA**
2. **Smart Contract Vulnerabilities (GitHub)** — https://github.com/kadenzipfel/smart-contract-vulnerabilities — Bagian oracle manipulation + flash loan dengan contoh kode rentan dan penjelasan. — **TERBUKTI BISA DIBUKA**

### 39. ffuf & wordlist
1. **ffuf (GitHub)** — https://github.com/ffuf/ffuf — Fuzzer web cepat (direktori, parameter, vhost) + dokumentasi lengkap. — **TERBUKTI BISA DIBUKA**
2. **SecLists (GitHub)** — https://github.com/danielmiessler/SecLists — Koleksi wordlist standar (direktori, subdomain, password, payload) yang dipakai ffuf dkk. — **TERBUKTI BISA DIBUKA**

### 40. PoC berkualitas
1. **HackerOne Docs — Quality Reports** — https://docs.hackerone.com/en/articles/8475116-quality-reports — Standar PoC yang meyakinkan triager (langkah reproduksi yang jelas dan minimal). — **TERBUKTI BISA DIBUKA**
2. **HackerOne Docs — Video Proof of Concept** — https://docs.hackerone.com/en/articles/9047911-video-proof-of-concept — Panduan PoC video — kapan video membantu dan bagaimana merekamnya dengan benar. — **TERBUKTI BISA DIBUKA**

### 41. Attack surface & threat modeling
1. **OWASP — Threat Modeling Cheat Sheet** — https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html — Cara memodelkan ancaman (STRIDE, aset, trust boundary) sebelum menguji. — **TERBUKTI BISA DIBUKA**
2. **OWASP — Attack Surface Analysis Cheat Sheet** — https://cheatsheetseries.owasp.org/cheatsheets/Attack_Surface_Analysis_Cheat_Sheet.html — Cara memetakan dan mengukur attack surface sebuah aplikasi. — **TERBUKTI BISA DIBUKA**

### 42. Wayback Machine & arsip
1. **Wayback Machine** — https://web.archive.org/ — Arsip halaman web lama — sumber endpoint, file JS, dan parameter yang sudah dihapus. — **TERBUKTI BISA DIBUKA**
2. **waybackurls (GitHub)** — https://github.com/tomnomnom/waybackurls — Tool menarik semua URL historis sebuah domain dari arsip Wayback. — **TERBUKTI BISA DIBUKA**

### 43. XXE
1. **PortSwigger — XXE Injection** — https://portswigger.net/web-security/xxe — XXE klasik sampai blind XXE via out-of-band + lab gratis. — **TERBUKTI BISA DIBUKA**
2. **OWASP — XML External Entity Prevention Cheat Sheet** — https://cheatsheetseries.owasp.org/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.html — Pencegahan XXE per parser — baca untuk tahu konfigurasi mana yang rentan. — **TERBUKTI BISA DIBUKA**

### 44. CSRF & session management
1. **PortSwigger — CSRF** — https://portswigger.net/web-security/csrf — Serangan CSRF dan bypass token + lab gratis. — **TERBUKTI BISA DIBUKA**
2. **OWASP — Cross-Site Request Forgery Prevention Cheat Sheet** — https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html — Mekanisme pertahanan CSRF (SameSite, token) — dasar menilai apakah proteksi bisa di-bypass. — **TERBUKTI BISA DIBUKA**

### 45. File upload bypass
1. **PortSwigger — File Upload Vulnerabilities** — https://portswigger.net/web-security/file-upload — Bypass validasi upload (ekstensi, MIME, polyglot) + lab gratis. — **TERBUKTI BISA DIBUKA**
2. **HackTricks — File Upload** — https://book.hacktricks.xyz/pentesting-web/file-upload — Katalog bypass upload per teknologi + trik ekstensi ganda dan null byte. — **TERBUKTI BISA DIBUKA**

### 46. Signature replay, ERC4626 vault, off-by-one
1. **OpenZeppelin Docs — ERC4626** — https://docs.openzeppelin.com/contracts/4.x/erc4626 — Referensi resmi standar vault ERC4626 (share/asset accounting) — dasar menemukan cacat accounting dan off-by-one. — **TERBUKTI BISA DIBUKA**
2. **Slither (GitHub)** — https://github.com/crytic/slither — Static analyzer Solidity yang mendeteksi pola rentan termasuk reentrancy dan masalah aritmatika; pakai untuk mengaudit vault. — **TERBUKTI BISA DIBUKA**

### 47. Analisis statis smart contract (Slither, Aderyn, grep)
1. **Slither (GitHub)** — https://github.com/crytic/slither — Static analyzer Solidity paling mapan (90+ detector) + panduan pemakaian. — **TERBUKTI BISA DIBUKA**
2. **Aderyn (GitHub)** — https://github.com/Cyfrin/aderyn — Static analyzer Rust-based dari Cyfrin, pelengkap Slither dengan detector berbeda. — **TERBUKTI BISA DIBUKA**

### 48. Cek duplikat & kebaruan sebelum submit
1. **HackerOne Docs — Duplicate Reports** — https://docs.hackerone.com/en/articles/8514410-duplicate-reports — Aturan duplikat resmi: kapan laporan dianggap duplikat dan bagaimana penanganannya. — **TERBUKTI BISA DIBUKA**
2. **HackerOne Docs — Duplicate Detection** — https://docs.hackerone.com/en/articles/8514430-duplicate-detection — Cara HackerOne mendeteksi duplikat — baca ini sebelum submit agar tidak membuang slot. — **TERBUKTI BISA DIBUKA**

---

## DIBLOKIR / TIDAK DITEMUKAN DARI VM (jangan dipakai — sudah dicek 29 Nov 2026)

| Sumber | Hasil cek | Keterangan |
|---|---|---|
| `book.hacktricks.xyz/recon` | **DIBLOKIR** (403 curl + 403 browser.open) | Halaman recon HackTricks tidak bisa dibuka sama sekali dari VM ini. Pakai penggantinya di topik 58 (WSTG + External Recon Methodology). |
| `docs.immunefi.com` | **DIBLOKIR** (curl gagal total, kode 000; browser.open gagal) | Seluruh docs Immunefi tidak bisa diakses dari VM. Untuk aturan Immunefi, pakai `immunefi.com/bug-bounty/` dan tabel severity di tiap halaman program. |
| `immunefi.com/severity-classification/` | **404** (dengan/tanpa trailing slash) | Halaman klasifikasi severity sudah dipindah/dihapus dari situs Immunefi. |
| HackerOne Docs jalur lama (`docs.hackerone.com/hackers/...`) | **404 semua** | Docs HackerOne pindah ke Intercom Help Center — pakai jalur baru `docs.hackerone.com/en/articles/<id>-<slug>`. |
| `docs.hackerone.com/hackers/how-to-write-a-good-report` | **404** | Diganti artikel baru: Submitting Reports + Quality Reports (sudah di daftar). |
| `docs.hackerone.com/hackers/reputation`, `.../signal-and-impact` | **404** | Diganti: Post-Submission Guide + Report States + Hacker Mediation (sudah di daftar). |
| `docs.hackerone.com/hackers/duplicate-submissions` | **404** | Diganti: Duplicate Reports + Duplicate Detection (sudah di daftar). |
| `www.bugcrowd.com/blog/how-to-write-a-bug-bounty-report/` dan `/resources/guides/` | **404** | Artikel spesifiknya sudah tidak ada; beranda blog BugCrowd sendiri masih 200 tapi terlalu umum untuk dijadikan sumber. |
| `book.hacktricks.xyz/pentesting-web/google-dorks`, `.../jwt`, `.../websockets` | **404** | Jalur HackTricks tersebut tidak ada (sudah diganti/ dipindah); penggantinya sudah dicantumkan per topik. |
| `consensys.github.io/smart-contract-best-practices/attacks/` | **404** | Jalur lama Consensys Best Practices sudah tidak ada. |
| `github.com/Secureum/mind-map`, `github.com/projectdiscovery/recon`, `github.com/cipher387/godork`, `github.com/immunefi-team/immunefi-vulnerability-severity-classification*` | **404** | Repo-repo tersebut tidak ditemukan (nama berubah / privat / dihapus). |
| `owasp.org/www-community/Attack_Surface_Analysis_Cheat_Sheet` | **404** | Wiki lama OWASP sudah pensiun; penggantinya di cheatsheetseries (sudah di daftar topik 41). |

---

## RINGKASAN VERIFIKASI

- **Total sumber yang dimasukkan ke daftar: 69** (21 untuk pelajaran hari ini 57–64, 48 untuk backlog 25–48).
- **Terbukti bisa dibuka: 69** — 68 via curl HTTP 200, 1 via browser.open (HackTricks Deserialization — curl kena 403 tapi halaman terbaca lengkap dan isinya sesuai topik).
- **Diblokir / tidak ditemukan (dicatat di tabel di atas, tidak dimasukkan ke daftar): 12 entri** — 2 benar-benar diblokir dari VM (HackTricks `/recon`, `docs.immunefi.com`), sisanya 404 karena jalur/repo sudah pindah atau dihapus.
- **Perubahan penting vs sesi sebelumnya:** PortSwigger Academy kini **bisa dibuka** dari VM (semua halaman dicek 200); HackerOne Docs pindah ke Intercom (`/en/articles/`); halaman severity Immunefi sudah tidak ada di URL lamanya.
