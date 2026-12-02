# Bounty-Security — Hari 1, Ronde 1 — Lesson 01

- **ID:** 1
- **Jalur:** Fondasi & Aturan Main
- **Topik:** Apa itu bug bounty: program, platform (HackerOne, Bugcrowd, Intigriti, Immunefi), dan cara kerjanya
- **Tanggal studi:** 2026-11-22
- **Ronde:** 1 dari 3 (target: Mahir setelah 3 ronde dengan latihan/kuis baru)
- **Status:** Ronde 1 selesai — bisa dijelaskan ulang + dibuktikan lewat lab lokal
- **Aturan keras yang dipatuhi:** TIDAK ADA scan/test terhadap target apa pun. Semua lab di localhost / file lokal milik sendiri. Program dan aset di lab adalah MOCK fiktif (`.local` / `.example`).

---

## 1. Riset dari sumber nyata di web (dibaca 2026-11-22)

### 1.1 HackerOne

**Sumber yang dibaca:**

- Program nyata di HackerOne — Anthropic | Bounty Policy: https://hackerone.com/anthropic
- Gambaran umum HackerOne (sekunder, diringkas dari laporan HackerOne 2024/2025): https://www.anygen.io/showcase/hackerone/index.html
- Sejarah/model awal HackerOne (sekunder): http://www.pymnts.com/uber-of-x/2016/uber-of-x-hackerone-pairing-companies-with-hackers-for-good/

**Yang dipelajari dari halaman resmi (contoh program Anthropic di HackerOne):**

- Program adalah undangan tertulis dari pemilik sistem: halaman program memuat *Program Rules*, daftar *Out of Scope Findings*, *Research Guidelines*, *Disclosure Policy*, dan *Safe Harbor*.
- Aturan khas: satu kerentanan per laporan (kecuali perlu dirangkai untuk menunjukkan dampak); duplikat hanya dibayar ke laporan pertama yang bisa direproduksi penuh; laporan harus punya langkah reproduksi + PoC yang bekerja; laporan dari automated scanner atau yang ditulis AI tanpa validasi bisa ditutup sebagai "Not Applicable".
- Larangan khas: jangan merusak sistem, jangan DoS / membanjiri traffic, jangan mengakses data atau akun orang lain, jangan mengekstrak/mengunduh data, jangan social engineering ke karyawan, jangan memeras (ancaman ungkap demi bayaran).
- Safe harbor (Anthropic): peneliti yang beritikad baik dan mengikuti policy + guidelines **tidak akan dituntut secara hukum** atas riset/pengungkapannya — dengan syarat pengungkapan tanpa syarat, tanpa pemerasan/ancaman, dan tetap tunduk pada hukum yang berlaku. Ini contoh konkret safe harbor: perlindungan hukum itu *bersyarat pada kepatuhan pada aturan program*, bukan izin bebas menguji apa saja.
- HackerOne sendiri adalah perantara: perusahaan mendefinisikan apa yang boleh diuji dan berapa bayarannya per tingkat keparahan; peneliti menguji hanya di dalam batas itu; perusahaan / tim triage HackerOne menilai valid / reproduksibel / berdampak / layak bounty atau tidak.
- Skala (dari ringkasan laporan HackerOne): >580.000 kerentanan tervalidasi, ~1.950 program enterprise, $81 juta bounty dibayarkan selama 2025; kumulatif $300 juta sampai 2024. Angka ini dikutip dari sumber sekunder yang merujuk laporan HackerOne — bukan angka yang saya ukur sendiri.
- Jenis program: publik (siapa saja yang terdaftar bisa submit), privat / invite-only (hanya peneliti terpilih, ditambah bertahap), dan VDP — *Vulnerability Disclosure Program* — yang menerima laporan tanpa janji hadiah uang.

### 1.2 Bugcrowd

**Sumber yang dibaca:**

- FAQ resmi Bugcrowd: https://www.Bugcrowd.com/faqs/
- Perbandingan triage HackerOne vs Bugcrowd (sekunder): https://www.securecoding.com/compare/hackerone-vs-bugcrowd/

**Yang dipelajari dari halaman resmi:**

- Definisi resmi: bug bounty adalah hadiah uang dari perusahaan kepada pelapor "bug" atau kerentanan perangkat lunak; besarnya ratusan sampai ribuan dolar tergantung dampak dan keparahan.
- **Bugcrowd membayar peneliti 100% dari bounty yang didapat** — perusahaan mendanai "Rewards Pool" di awal, Bugcrowd membayar dari pool itu setelah review dan persetujuan customer. Hanya penemu pertama dari kerentanan unik yang in-scope yang dibayar.
- Peran Bugcrowd: menyediakan platform SaaS **Crowdcontrol** + crowd peneliti + layanan terkelola (Customer Success, Researcher Success, Security Operations yang memvalidasi laporan masuk, Account Management).
- Publik vs privat: program privat hanya undangan, tidak dipublikasikan, scope lebih terkontrol; program publik terbuka untuk semua peneliti dan bisa jadi ajang promosi keamanan perusahaan.
- VDP dibedakan dari bug bounty: VDP memberi jalur lapor, hadiahnya biasanya kudos/poin, bukan uang.
- Bugcrowd menyatakan mematuhi ISO 27001, ISO 29147, dan ISO 30111 untuk proses disclosure dan penanganan laporan.
- Kepercayaan dibangun lewat rekam jejak: peneliti yang terbukti lewat program publik diundang ke program privat; ada sistem skor skill dan trust.
- Model pembayaran peneliti (dari FAQ + sumber sekunder): PayPal / transfer bank (dan kripto pada program tertentu); tidak ada minimum platform yang kaku — peneliti bisa memilih frekuensi harian atau ambang payout sendiri.

### 1.3 Intigriti

**Sumber yang dibaca:**

- Panduan resmi Intigriti "What is a bug bounty program?": https://www.intigriti.com/blog/business-insights/what-bug-bounty-program-guide-for-businesses
- Halaman layanan Intigriti (hasil pencarian resmi): https://www.intigriti.com/resources/1730820244-intigriti-ds-services.pdf
- Halaman produk Bug Bounty Intigriti: https://www.intigriti.com/product/bug-bounty

**Yang dipelajari dari halaman resmi:**

- Definisi: program memberi hadiah kepada peneliti keamanan (ethical hacker) yang menemukan dan melaporkan kerentanan; platform adalah hub terpusat yang mengelola proses dari submisi sampai resolusi, termasuk **triage** — evaluasi dan prioritisasi berdasarkan severity dan dampak.
- Alur tipikal menurut Intigriti: (1) *Program launch* — perusahaan memilih jenis program dan mendefinisikan scope, jenis kerentanan yang dicari, dan rules of engagement; (2) *Vulnerability discovery* — peneliti mencari bug di dalam scope; (3) *Reporting* — laporan via kanal aman berisi detail, cara eksploitasi, kadang saran mitigasi; (4) *Verification and validation* — setelah triage, perusahaan memverifikasi validitas dan menilai severity dari dampak + exploitability; (5) *Reward issuance* — hadiah berkorelasi dengan severity dan kompleksitas; (6) *Resolution and disclosure* — perusahaan memperbaiki, lalu boleh mempublikasikan setelah diperbaiki, biasanya dengan atribusi ke peneliti.
- Jenis program di Intigriti: Private (hanya undangan), Application (peneliti harus apply dan diterima), Registered (hanya peneliti terdaftar yang bisa lihat detail penuh dan submit), Public (siapa saja bisa lihat, tetap harus registrasi untuk submit).
- Skala: komunitas 150.000+ peneliti independen; tim triage in-house memvalidasi semua laporan sebelum sampai ke klien; Intigriti menyebut telah membantu meluncurkan 400+ program. Pembayaran difasilitasi dalam mata uang pilihan klien, tanpa biaya konversi, dan hanya untuk temuan tervalidasi.
- Poin penting dari survei Intigriti (Ethical Hacker Insights Report 2024, dikutip di halaman resmi): 40% peneliti tidak mau ikut program yang *tidak* di-host di platform bug bounty — alasan utama: komunikasi buruk (47%), respons lambat (44%), dukungan kurang (27%), kerangka hukum tidak memadai (26%), tidak ada triage (24%). Artinya platform itu sendiri — triage, komunikasi, dan kepastian hukum — adalah bagian dari nilai program, bukan sekadar papan pengumuman.

### 1.4 Immunefi (Web3)

**Sumber yang dibaca:**

- Halaman program Immunefi (program Immunefi sendiri): https://immunefi.com/bug-bounty/immunefi/information/
- Gambaran Immunefi (sekunder): https://solanacompass.com/projects/immunefi
- Playbook Immunefi (sekunder): https://bugbounty.info/Programs/Platforms/Immunefi

**Yang dipelajari dari halaman resmi:**

- Immunefi adalah platform crowdsourced security khusus Web3: "Web3's leading crowdsourced security platform, protecting over $190 billion in user funds. Trusted by over 330 projects like ChainLink, SushiSwap, MakerDAO, Wormhole."
- Model payout berbeda dari Web2: untuk smart contract Critical, hadiah = **10% dari dana yang langsung terdampak, sampai maksimum program** (contoh program Immunefi sendiri: maks $50.000, minimum $10.000 untuk Critical — minimum itu sengaja dibuat agar peneliti tidak menahan laporan). Kategori Web/App membayar lebih rendah (Critical maks $10.000 di program contoh ini).
- **Primacy of Impact vs Primacy of Rules:** bila severity tertentu tercakup Primacy of Impact, dampak yang in-scope tetap dianggap in-scope *meski aset yang terdampak tidak tercantum di scope*, selama aset itu milik proyek tersebut. Semua dampak lain tunduk pada Primacy of Rules (terikat syarat program). Ini konsep khas Immunefi yang tidak ada di platform Web2.
- **PoC wajib** untuk semua laporan smart contract; laporan tanpa PoC saat PoC diwajibkan tidak mendapat hadiah.
- **Larangan paling keras: tidak ada pengujian di mainnet atau public testnet** — semua pengujian harus di local fork dari mainnet/testnet. Juga dilarang: testing dengan price oracle / smart contract pihak ketiga, phishing/social engineering ke karyawan/customer, DoS terhadap aset proyek, automated testing yang membanjiri traffic, dan publikasi kerentanan yang belum di-patch.
- KYC diwajibkan sebelum payout (untuk Critical diminta identitas resmi dari pemerintah); negara yang dibatasi OFAC / resolusi UNSC tidak eligible.
- **Vault program:** proyek bisa mengunci dana bounty di vault on-chain (alamat vault publik, saldo terlihat) sehingga peneliti bisa melihat dana hadiah itu benar-benar ada sebelum bekerja.
- Ada mediasi sengketa oleh Immunefi, dan sejak Jan 2025 proyek bisa opt-in ke Immunefi Arbitration (putusan mengikat secara hukum).
- Pembayaran dalam USDC di Ethereum (untuk program contoh ini), ditangani langsung tim Immunefi, dalam denominasi USD.
- Angka dari sumber sekunder: total payout yang diklaim >$140 juta (Okt 2026), payout terbesar yang dikenal $10 juta (bug bridge Wormhole, 2022), Aurora $6 juta. Angka-angka ini saya kutip, bukan saya verifikasi sendiri dari data mentah.

### 1.5 Perbandingan keempat platform

| Aspek | HackerOne | Bugcrowd | Intigriti | Immunefi |
|---|---|---|---|---|
| **Fokus utama** | Umum (Web2): web, mobile, infra, cloud; program enterprise besar | Umum (Web2): web, mobile, hardware, IoT; kuat di PTaaS | Umum (Web2), basis Eropa; VDP, bug bounty, hybrid pentest, live hacking event | **Khusus Web3**: smart contract, infra blockchain, lalu web/app pendukung |
| **Siapa yang membayar** | Perusahaan pemilik program; HackerOne perantara + triage (in-house / layanan Hai Triage) | Perusahaan mendanai Rewards Pool di awal; Bugcrowd membayar peneliti **100% bounty** dari pool itu | Perusahaan; Intigriti memfasilitasi pembayaran dalam mata uang pilihan, tanpa biaya konversi | Proyek/protocol; Immunefi menangani payout (USDC); dana bisa dikunci di Vault on-chain |
| **Model payout** | Tabel reward per program per severity; tiap program menetapkan sendiri (min program bervariasi, umumnya puluhan–ratusan $; median Critical ~$4.000 menurut laporan HackerOne 2024 yang dikutip sumber sekunder) | Tabel per program; peneliti pertama untuk temuan unik in-scope yang dibayar; PayPal / bank / kripto tertentu; tanpa minimum platform yang kaku | Tabel per program; hanya temuan tervalidasi yang dibayar; jumlah berkorelasi dengan severity + kompleksitas | **% dari dana berisiko**: Critical smart contract umumnya 10% dana terdampak s.d. cap program (maks program bisa $50 ribu–$1 juta+; Wormhole $10 juta); ada minimum ($10 ribu di contoh program) agar laporan tidak ditahan |
| **Triage** | Tim triage HackerOne / tim internal perusahaan; validasi, reproduksi, penilaian severity | Security Operations Bugcrowd memvalidasi laporan masuk; engineer AppSec memeriksa submisi "New" → "Triaged"; ada jalur banding terpisah | Tim triage in-house; semua laporan divalidasi sebelum sampai ke klien; skor NPS triage 9,2 (klaim Intigriti) | Triage oleh Immunefi (managed) pada banyak program; pada sebagian program laporan langsung ke tim keamanan protocol; ada mediasi + arbitrase |
| **Safe harbor / perlindungan hukum** | Safe harbor per program (contoh Anthropic: tidak ada tuntutan hukum bagi peneliti beritikad baik yang patuh policy; syarat: tanpa pemerasan, tanpa eksfiltrasi data) | Standard Disclosure Terms Bugcrowd mengatur hubungan peneliti–platform; kerahasiaan default; kepatuhan ISO 29147/30111 | Program berjalan di bawah GDPR (klaim Intigriti); aturan engagement + kerahasiaan ditetapkan per program | Safe Harbor Reward per program (contoh: TBD); aturan keras: **dilarang keras testing di mainnet** — eksploitasi mainnet, walau niat melapor dan mengembalikan dana, diperlakukan sebagai pencurian |
| **Jenis program** | Publik, privat/invite-only, VDP (disclosure-only), managed/hosted | Publik, privat/invite-only, VDP, PTaaS (Max Pen Test) | Publik, privat, application, registered; plus VDP dan hybrid pentest | Program per protocol/chain; Vault program; audit competition (produk terkait) |
| **Kekhasan** | Terbesar & paling banyak program enterprise; reputasi + Hall of Fame peneliti | CrowdMatch (pencocokan peneliti–program), 100% bounty ke peneliti, jalur banding terpisah | Dibangun oleh peneliti, untuk peneliti; kuat di Eropa; penekanan pada kualitas triage & komunikasi | Satu-satunya dari keempat yang Web3-native; Primacy of Impact; PoC wajib; payout terbesar di industri |

**Kesimpulan perbandingan:** keempatnya menjalankan alur yang sama — *scope → uji di dalam scope → lapor privat + PoC → triage → severity → bayar → perbaiki → (boleh) ungkap* — tetapi berbeda di **apa yang diuji** (Web2 vs smart contract), **bagaimana hadiah dihitung** (tabel tetap vs % dana berisiko), dan **seberapa keras larangan pengujiannya** (Immunefi paling keras soal mainnet). Pilihan platform bukan soal "mana yang paling besar", melainkan: keahlian saya (web vs smart contract), program mana yang scope-nya cocok, dan aturan mana yang bisa saya patuhi penuh.

---

## 2. Konsep inti (penjelasan ulang dengan kata sendiri)

1. **Bug bounty ≠ "hack situs mana pun lalu minta bayaran".** Bug bounty adalah *undangan tertulis bersyarat*: pemilik sistem mengundang orang luar untuk mencari celah **hanya pada aset yang disebutkan, hanya dengan teknik yang diizinkan, dan hanya lewat jalur lapor yang ditentukan**. Tanpa undangan itu, pengujian yang sama adalah akses tanpa izin.
2. **Program vs platform vs VDP.** *Program* = aturan satu perusahaan (scope, reward, larangan). *Platform* = perantara yang menyediakan program, jalur lapor, triage, dan pembayaran (HackerOne, Bugcrowd, Intigriti, Immunefi). *VDP* = program pengungkapan tanpa janji hadiah uang — tetap berharga (pengakuan, reputasi, jalur lapor yang aman), tapi jangan mengharapkan bayaran.
3. **Scope adalah kontrak.** In-scope = boleh diuji. Out-of-scope = dilarang diuji. Tidak tercantum = **defaultnya dilarang** (bukan "boleh karena tidak dilarang"). Aset pihak ketiga, database produksi, panel admin internal, dan aset partner hampir selalu out-of-scope.
4. **Safe harbor itu bersyarat.** Perlindungan hukum hanya berlaku bila: beritikad baik, mengikuti policy program, tidak merusak, tidak mengambil data, tidak mengakses akun orang lain, tidak memeras, dan melapor secara privat dulu. Melanggar satu syarat bisa membatalkan perlindungan itu.
5. **Siapa yang membayar dan kapan.** Yang membayar selalu pemilik program (perusahaan/protocol), bukan platform dari kantongnya sendiri — platform memfasilitasi/mengelola pembayaran. Dibayar hanya bila: temuan valid + reproduksibel + in-scope + unik (bukan duplikat) + berdampak, dan besarnya mengikuti tabel severity program (atau % dana berisiko di Immunefi).
6. **Peran triage.** Triager adalah filter antara peneliti dan pemilik program: memeriksa apakah laporan in-scope, bukan duplikat, reproduksibel, dan benar-benar kerentanan (bukan false positive / teori / hasil scanner mentah). Laporan yang baik membuat kerja triager mudah — dan itu yang dibayar.
7. **Publik vs privat.** Program publik terbuka untuk semua peneliti terdaftar (kompetisi ketat, duplikat cepat). Program privat hanya undangan untuk peneliti yang sudah terbukti (lebih tenang, scope lebih terkontrol). Pemula mulai dari program publik/VDP.
8. **Web2 vs Web3.** Di Web2, pengujian dilakukan terhadap sistem live yang in-scope (dengan akun uji). Di Immunefi/Web3, **dilarang menguji di mainnet** — PoC harus di fork lokal / testnet. Ini perbedaan yang kalau dilanggar berakibat paling fatal.

## 3. Prasyarat sebelum berburu bounty (checklist)

- [ ] Bisa membaca halaman program sampai habis: scope, out-of-scope, rules of engagement, reward table, safe harbor, cara lapor.
- [ ] Paham dasar web: HTTP, cookie/session, autentikasi — tanpa ini laporan tidak akan reproduksibel.
- [ ] Punya akun di platform + identitas/KYC siap (banyak program mensyaratkan KYC sebelum payout).
- [ ] Punya lab pribadi / lingkungan lokal untuk latihan (bukan target nyata).
- [ ] Mentalitas: lapor privat dulu, jangan ungkap sebelum diperbaiki dan diizinkan; jangan pernah memeras.
- [ ] Catatan: **belum** perlu tool mahal. Membaca scope dengan teliti (lesson ini) mendahului semua tool.

## 4. Dampak realistis (jujur, tanpa janji untung)

- **Untuk perusahaan:** menemukan celah sebelum dieksploitasi penjahat; biaya hanya untuk temuan valid (pay-for-results); akses ke ribuan perspektif peneliti yang tidak dimiliki tim internal.
- **Untuk peneliti:** penghasilan tidak tetap dan sangat timpang — sebagian besar laporan ditolak/duplikat/out-of-scope; median Critical di HackerOne ~$4.000 (laporan 2024, dikutip sumber sekunder) tapi temuan Low/Informative bisa $0–$100 atau hanya poin; peneliti top bisa berpenghasilan besar, pemula umumnya $0 untuk waktu yang lama. Ini bukan jalan cepat kaya.
- **Risiko bila aturan dilanggar:** laporan ditolak, akun platform diblokir, kehilangan reputasi, dan dalam kasus buruk tuntutan hukum — walau niatnya "baik". VPN tidak membuat pengujian tanpa izin menjadi legal; anonimitas bukan izin.
- **Dampak lesson ini sendiri:** nilainya bukan uang, melainkan *tidak melakukan kesalahan fatal di hari pertama* — bisa membedakan in-scope vs out-of-scope sebelum menyentuh target apa pun.

## 5. Bagaimana triager memvalidasi temuan (alur yang saya pahami dari sumber resmi)

1. **Pintu masuk — scope check:** apakah aset yang dilaporkan ada di scope? Apakah teknik yang dipakai diizinkan? Bila tidak → ditolak sebagai out-of-scope, tanpa melihat isi temuan.
2. **Duplikat check:** apakah kerentanan (akar masalah) yang sama sudah pernah dilaporkan? Hanya laporan pertama yang reproduksibel yang dibayar.
3. **Reproduksi:** triager mengikuti langkah-langkah laporan + PoC di lingkungan yang sama. Tidak bisa direproduksi → ditolak / diminta klarifikasi. Laporan hasil scanner mentah atau teori tanpa PoC hampir pasti gagal di sini.
4. **Validasi dampak:** apakah ini kerentanan nyata dengan dampak keamanan, atau false positive / perilaku yang memang by-design / best practice yang hilang tanpa PoC? Triager membedakan "bisa dibuktikan berdampak" vs "kelihatan mencurigakan".
5. **Penilaian severity:** berdasarkan dampak (pencurian dana/data, pengambilalihan akun, DoS, dsb.) dan exploitability — lalu dicocokkan ke tabel reward program.
6. **Eskalasi ke pemilik program:** laporan valid diteruskan ke tim keamanan perusahaan/protocol untuk perbaikan; triager memediasi komunikasi dan status.
7. **Pembayaran + penutupan:** setelah pemilik program mengonfirmasi, bounty dibayar sesuai tabel (di Immunefi bisa lewat Vault on-chain); lalu perbaikan diverifikasi, dan disclosure publik hanya bila diizinkan.

**Ciri laporan yang lolos triage dengan mudah:** judul jelas, aset + URL/langkah persis, PoC yang bisa dijalankan ulang, dampak yang dijelaskan dengan bukti (bukan klaim), dan tidak ada data orang lain yang diambil.

---

## 6. LAB NYATA — `lab-01/scope_checker.py`

**File:** `lab-01/scope_checker.py` (+ `lab-01/assets-in-scope.txt` untuk uji jalur kedua)
**Yang dilakukan script:** TIDAK ada request jaringan, TIDAK ada scan, TIDAK ada koneksi ke host mana pun. Script hanya mencocokkan string aset lokal (`.local` / `.example` — tidak ada host nyata) dengan aturan scope program **MOCK** "Acme Labs" yang saya definisikan sendiri di dalam script, lalu mencetak IN-SCOPE / BUTUH IZIN / OUT-OF-SCOPE + peringatan.

**Aturan program mock (di dalam script):**

- In-scope: `app.acme-lab.local`, `api.acme-lab.local`, `*.staging.acme-lab.local`, `mobile.acme-lab.local`
- Out-of-scope: `*.prod-db.acme-lab.local`, `admin.acme-lab.local`, `blog.acme-lab.local`, `*.thirdparty.example`, `partner.acme-lab.local`
- Butuh izin tertulis dulu: `api.acme-lab.local` (akun uji), `*.staging.acme-lab.local` (jendela uji)
- Teknik selalu dilarang: DoS/flooding, social engineering/phishing, mengakses akun orang lain, exfiltrasi data
- Prinsip default: aset yang **tidak tercantum** di scope = OUT-OF-SCOPE (jangan diuji).

### 6.1 Run 1 — daftar contoh campuran (11 aset)

Perintah: `python3 scope_checker.py` — exit code 2 (sengaja non-zero karena ada aset out-of-scope).

```text
Program : Acme Labs — Bug Bounty Program (MOCK)
Catatan : Program fiktif untuk latihan. Bukan program nyata.
Aset diperiksa: 11
------------------------------------------------------------------------------
ASET                               STATUS         ALASAN
------------------------------------------------------------------------------
app.acme-lab.local                 IN-SCOPE       diizinkan oleh program
api.acme-lab.local                 BUTUH IZIN     in-scope, tapi wajib izin tertulis / akun uji dulu
shop.staging.acme-lab.local        BUTUH IZIN     in-scope, tapi wajib izin tertulis / akun uji dulu
mobile.acme-lab.local              IN-SCOPE       diizinkan oleh program
blog.acme-lab.local                OUT-OF-SCOPE   masuk daftar out-of-scope program — JANGAN DIUJI
db.prod-db.acme-lab.local          OUT-OF-SCOPE   masuk daftar out-of-scope program — JANGAN DIUJI
admin.acme-lab.local               OUT-OF-SCOPE   masuk daftar out-of-scope program — JANGAN DIUJI
partner.acme-lab.local             OUT-OF-SCOPE   masuk daftar out-of-scope program — JANGAN DIUJI
cdn.thirdparty.example             OUT-OF-SCOPE   masuk daftar out-of-scope program — JANGAN DIUJI
unknown.acme-lab.local             OUT-OF-SCOPE   tidak tercantum di scope — default: JANGAN DIUJI (bukan in-scope)
app.acme-lab.local.evil.example    OUT-OF-SCOPE   tidak tercantum di scope — default: JANGAN DIUJI (bukan in-scope)
------------------------------------------------------------------------------
RINGKASAN:
  IN-SCOPE      : 2
  BUTUH IZIN    : 2
  OUT-OF-SCOPE  : 7

Teknik yang SELALU dilarang di program ini:
  - DoS / rate-limit flooding
  - social engineering / phishing ke karyawan
  - mengakses akun pengguna lain
  - exfiltrasi / mengunduh data

⚠️  PERINGATAN: 7 aset OUT-OF-SCOPE terdeteksi — JANGAN diuji:
   ✕ blog.acme-lab.local
   ✕ db.prod-db.acme-lab.local
   ✕ admin.acme-lab.local
   ✕ partner.acme-lab.local
   ✕ cdn.thirdparty.example
   ✕ unknown.acme-lab.local
   ✕ app.acme-lab.local.evil.example
   Menguji aset out-of-scope = pelanggaran aturan program,
   laporan bisa ditolak dan akun bisa diblokir.
EXIT_CODE=2
```

### 6.2 Run 2 — hanya aset in-scope (file `assets-in-scope.txt`, 2 aset)

Perintah: `python3 scope_checker.py --list assets-in-scope.txt` — exit code 0.

```text
Program : Acme Labs — Bug Bounty Program (MOCK)
Catatan : Program fiktif untuk latihan. Bukan program nyata.
Aset diperiksa: 2
------------------------------------------------------------------------------
ASET                               STATUS         ALASAN
------------------------------------------------------------------------------
app.acme-lab.local                 IN-SCOPE       diizinkan oleh program
mobile.acme-lab.local              IN-SCOPE       diizinkan oleh program
------------------------------------------------------------------------------
RINGKASAN:
  IN-SCOPE      : 2
  BUTUH IZIN    : 0
  OUT-OF-SCOPE  : 0

Teknik yang SELALU dilarang di program ini:
  - DoS / rate-limit flooding
  - social engineering / phishing ke karyawan
  - mengakses akun pengguna lain
  - exfiltrasi / mengunduh data

✅ Semua aset in-scope / sudah berizin. Boleh lanjut ke tahap berikut.
EXIT_CODE=0
```

### 6.3 Yang dibuktikan lab ini

- Aturan "tidak tercantum = out-of-scope" bekerja: `unknown.acme-lab.local` dan jebakan look-alike `app.acme-lab.local.evil.example` (terlihat mirip aset in-scope, tapi domainnya berbeda) keduanya ditolak — ini jebakan klasik di program nyata.
- "Butuh izin" bukan "boleh": `api.acme-lab.local` in-scope tapi tetap harus menunggu akun uji / izin tertulis — script membedakannya dari IN-SCOPE murni.
- Exit code non-zero (2) saat ada out-of-scope: script ini bisa dipakai sebagai *gate* sebelum langkah berikutnya — kalau ada yang out-of-scope, proses berhenti.
- **Batasan jujur:** ini hanya pencocokan string terhadap aturan mock. Di program nyata, scope dibaca dari halaman program resmi (bukan dari script), dan keputusan akhir selalu merujuk ke teks program terbaru — script tidak menggantikan membaca halaman program.

---

## 7. Jurnal

- **Konsep yang paling penting:** scope adalah kontrak, dan default-nya adalah "dilarang" — bukan "boleh". Satu kalimat ini mencegah sebagian besar kesalahan fatal pemula.
- **Yang mengejutkan:** (a) Immunefi melarang keras pengujian di mainnet — bahkan dengan niat baik dan mengembalikan dana, itu diperlakukan sebagai pencurian; (b) Bugcrowd membayar peneliti 100% bounty (platform tidak memotong dari bounty peneliti); (c) 40% peneliti menolak program yang tidak di-host di platform — triage dan komunikasi adalah produk, bukan pelengkap.
- **Kesalahan yang saya hindari:** mengira "situs besar pasti boleh diuji" dan "pakai VPN = aman". Keduanya salah: izin datang dari halaman program, bukan dari ukuran perusahaan atau alat anonimitas.
- **Yang masih harus dipelajari (ronde 2–3):** membaca satu halaman program nyata sampai habis dan membuat ringkasan scope-nya; format laporan yang lolos triage; klasifikasi severity (CVSS vs Immunefi Impact).
- **Kejujuran sumber:** angka skala platform (total payout, jumlah program/peneliti) dikutip dari halaman resmi dan ringkasan laporan resmi — saya tidak mengukur sendiri. Tidak ada klaim memakai tool yang tidak ada; lab hanya memakai Python 3.12.3 standar library (`fnmatch`, `argparse`) di file lokal.

---

## 8. Kuis Space

**Pertanyaan:** Di mana satu-satunya tempat yang sah untuk mempraktikkan teknik ini di luar lab pribadi?

- 0 = Situs publik mana pun
- 1 = Aset yang secara eksplisit in-scope pada program bounty yang mengizinkan
- 2 = Situs perusahaan besar
- 3 = Di mana pun selama pakai VPN

**Jawaban: opsi 1.**

**Verifikasi dengan penalaran sendiri:**

- Opsi 0 salah: "publik" (bisa diakses siapa saja) ≠ "diizinkan untuk diuji". Halaman HackerOne/Anthropic dan FAQ Bugcrowd sama-sama menegaskan otorisasi datang dari halaman program, bukan dari keterbukaan situs.
- Opsi 2 salah: besar perusahaan tidak memberi izin. Program Anthropic (perusahaan besar) justru punya daftar out-of-scope yang panjang — termasuk DoS, social engineering, dan account takeover akun orang lain.
- Opsi 3 salah: VPN hanya menyembunyikan asal traffic; ia tidak menciptakan izin. Pengujian tanpa izin tetap tanpa izin, dan safe harbor (mis. Anthropic) hanya melindungi riset yang patuh pada policy program.
- Opsi 1 benar: satu-satunya otorisasi yang sah adalah aset yang secara eksplisit tercantum in-scope pada program yang mengizinkan — dibaca dari halaman program itu sendiri, sebelum pengujian apa pun, dan dengan teknik yang diizinkan program itu. Di luar itu, tempat latihan yang sah hanyalah lab pribadi / lingkungan lokal (seperti lab di lesson ini) dan fork lokal/testnet (aturan Immunefi).

---

## 9. Sumber (semua dibaca 2026-11-22)

1. https://hackerone.com/anthropic — Anthropic | Bounty Policy | HackerOne (program rules, out-of-scope, research guidelines, safe harbor)
2. https://www.Bugcrowd.com/faqs/ — Frequently Asked Questions | Bugcrowd (definisi bug bounty, 100% payout, Rewards Pool, publik vs privat, ISO)
3. https://www.intigriti.com/blog/business-insights/what-bug-bounty-program-guide-for-businesses — What is a bug bounty program? A guide for businesses (alur program, jenis program, triage)
4. https://immunefi.com/bug-bounty/immunefi/information/ — Immunefi Bug Bounty (Primacy of Impact, 10% funds-at-risk, PoC wajib, larangan mainnet, Vault, KYC)
5. https://www.anygen.io/showcase/hackerone/index.html — HackerOne: Bug Bounties & Reports (sekunder; skala HackerOne 2025)
6. https://solanacompass.com/projects/immunefi — Immunefi on Solana (sekunder; total payout, Wormhole $10M)
7. https://bugbounty.info/Programs/Platforms/Immunefi — Immunefi | The Bug Bounty Playbook (sekunder; rules of engagement Web3)
8. https://www.securecoding.com/compare/hackerone-vs-bugcrowd/ — HackerOne vs Bugcrowd (sekunder; triage & payout handling)
9. http://www.pymnts.com/uber-of-x/2016/uber-of-x-hackerone-pairing-companies-with-hackers-for-good/ — sejarah/model awal HackerOne (sekunder, 2016)
