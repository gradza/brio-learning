# Bounty-Security — Lesson 02 (Ronde 1)
## Enumerasi subdomain: certificate transparency (crt.sh), DNS, dan wordlist

- **Jalur:** Recon & OSINT (jalur 2 dari 8)
- **ID lesson:** 2 · **Ronde:** 1 · **Tanggal:** Sabtu, 22 November 2026 (~10:15–10:25 WIB)
- **Status:** SELESAI (Ronde 1) — dipelajari sampai bisa dijelaskan ulang + dibuktikan dengan lab nyata
- **Aturan keras Space:** hanya uji di dalam scope program bounty yang mengizinkan; tidak pernah di luar itu. Lab di file ini: pasif (log CT publik + DNS lookup) atas domain contoh publik `example.com`, tanpa satu pun request HTTP ke target.

---

## 1. Ringkasan — apa yang dipelajari (versi bisa dijelaskan ulang)

Enumerasi subdomain = menyusun daftar hostname yang ada di bawah satu domain
(`www`, `api`, `staging`, …). Ini langkah pertama recon: tiap subdomain adalah
permukaan serangan baru — server dev yang lupa dimatikan, panel admin, API lama.
Ada dua keluarga teknik:

| Keluarga | Cara kerja | Mengirim trafik ke target? |
|---|---|---|
| **Pasif — Certificate Transparency (crt.sh)** | Baca log sertifikat TLS publik; tiap sertifikat mencantumkan nama host (SAN) | **Tidak.** Query ke server crt.sh (Sectigo), bukan ke target |
| **Pasif — agregator/OSINT** | subfinder/amass mode pasif, arsip web, mesin pencari | Tidak (ke sumber pihak ketiga) |
| **Aktif — DNS wordlist brute-force** | Tebak nama dari wordlist (`dev`, `staging`, …), tanya ke DNS resolver apakah nama itu resolve | Ya — query DNS ke resolver (bukan HTTP ke host target), tapi tetap terhitung "aktif" dan butuh izin/scope |

**Tiga pelajaran terbesar hari ini:**

1. **CT log adalah arsip permanen, bukan daftar "yang masih hidup".** Log bersifat
   append-only: nama yang sertifikatnya sudah mati 10 tahun lalu tetap muncul.
   Hasil crt.sh harus selalu divalidasi ulang dengan DNS.
2. **Satu baris sertifikat ≠ satu subdomain.** Di lab ini 85 baris sertifikat hanya
   menghasilkan **7 hostname DNS yang benar** di bawah `example.com` — sisanya
   duplikat precertificate, wildcard, SAN email, teks CN, bahkan satu nama dari
   domain lain (`testexample.com`).
3. **Cek wildcard dulu, atau semua hasilmu sampah.** Lab DNS di VM ini
   "menemukan" 16/16 nama — ternyata **palsu**: resolver sandbox menjawab
   SEMUA nama (termasuk nama ngawur di `google.com`) dengan IP sintetis
   berurutan. Tanpa kontrol wildcard, seorang hunter akan melaporkan 16
   false positive. Ini bukti langsung kenapa prosedur validasi itu wajib,
   bukan formalitas.

---

## 2. Riset dari sumber nyata

### 2.1 Certificate Transparency & crt.sh — cara kerja

- **Certificate Transparency (CT)** adalah sistem log publik tempat Certificate
  Authority (CA) wajib mencatat setiap sertifikat TLS yang diterbitkannya.
  Didefinisikan di **RFC 6962**, digantikan **RFC 9162**. Log berbentuk
  **append-only Merkle tree**: sertifikat hanya bisa ditambah, tidak bisa
  dihapus/diubah. Browser (Chrome sejak April 2018, Apple, Firefox sejak v135)
  menolak sertifikat yang tidak tercatat di log — CA menyertakan bukti pencatatan
  berupa **Signed Certificate Timestamp (SCT)**.
- **Kenapa ini membocorkan subdomain:** field **Subject Alternative Name (SAN)**
  sertifikat mencantumkan semua hostname yang dicakup sertifikat itu — termasuk
  `staging`, `admin`, `internal-api`, dsb. — dan SAN itu publik selamanya.
  CT dibuat untuk menangkap sertifikat palsu (kasus DigiNotar 2011), tapi efek
  sampingnya adalah direktori subdomain gratis.
- **crt.sh** (dioperasikan Sectigo) adalah mesin pencari gratis di atas semua log CT
  besar (Google Argon, Cloudflare Nimbus, Let's Encrypt Oak, DigiCert). Cara pakai:
  - Web: `https://crt.sh/?q=%25.example.com` (`%25` = `%` yang di-URL-encode,
    wildcard crt.sh).
  - JSON untuk scripting: `https://crt.sh/?q=%25.example.com&output=json` —
    tiap entri punya field `name_value` (nama-nama, dipisah newline),
    `issuer_name`, `not_before`, `not_after`, `id`.
  - Opsi `exclude=expired` menyembunyikan sertifikat kedaluwarsa.
  - Alternatif: PostgreSQL publik read-only crt.sh, dan Cert Spotter API
    (hanya sertifikat yang belum kedaluwarsa).
- **Keterbatasan CT** (semua sumber sepakat):
  - Tidak menampilkan host di balik **sertifikat wildcard** (`*.example.com`
    hanya tercatat sebagai wildcard — nama individualnya tidak pernah masuk log).
  - Tidak menampilkan host yang hanya pakai sertifikat CA privat/internal.
  - Menampilkan **sejarah**, bukan kondisi kini: nama yang DNS-nya sudah dihapus
    tetap muncul; tiap penerbitan tercatat 2x (precertificate + sertifikat final).
  - crt.sh gratis dan **sering lambat/timeout** — query besar bisa 502/404;
    tunggu dan ulangi (terbukti di lab ini, §3.1).

### 2.2 DNS enumeration & wordlist — cara kerja

- **DNS enumeration** = menanyakan ke DNS apakah suatu nama ada. Record yang
  relevan: `A/AAAA` (IP), `NS` (nameserver), `MX` (mail), `TXT`, `CNAME`, `SOA`.
- **Wordlist brute-force (aktif):** ambil daftar kata umum (`www`, `mail`, `api`,
  `dev`, `staging`, `test`, `admin`, `vpn`, … — wordlist standar:
  **SecLists/Discovery/DNS/**), gabungkan jadi `<kata>.<domain>`, resolve satu
  per satu. Yang resolve = kandidat subdomain. Tool yang melakukan ini:
  `gobuster dns`, `dnsenum --enum -f <wordlist>`, `dnsrecon -t brt`,
  `amass enum -active -brute -w <wordlist>`, `fierce`, `sublist3r --bruteforce`,
  atau loop `dig` sederhana:
  `while read s; do dig "$s".<domain> +short; done < wordlist.txt`
  (HackTricks, "53 - DNS").
- **Teknik DNS lain yang dikenal (tidak dipraktikkan di lab ini):** zone transfer
  `AXFR` (hanya bila nameserver salah konfigurasi mengizinkannya — kini hampir
  selalu diblokir), **NSEC/NSEC3 zone walking** (merangkai record DNSSEC untuk
  membaca isi zone tanpa wordlist), dan **permutasi** (altdns: variasikan nama
  yang sudah dikenal, mis. `api-v2`, `dev2`).
- **Jebakan #1 — wildcard DNS:** bila domain punya record wildcard (`*`), SEMUA
  tebakan resolve, termasuk yang tidak ada. Prosedur wajib: query dulu satu nama
  yang pasti tidak ada (mis. `this-name-should-not-exist-xyz123.<domain>`); bila
  ikut resolve, hasilnya tidak bisa dipercaya dan harus difilter (bandingkan IP
  jawaban dengan IP wildcard). Lab ini membuktikan jebakan ini secara langsung (§4).
- **Jebakan #2 — "resolve" ≠ "hidup" ≠ "rentan".** Nama yang resolve hanya berarti
  ada record DNS. Apakah port terbuka, layanan apa, apakah bisa takeover — itu
  langkah berikut, dan masing-masing punya aturan scope sendiri.

### 2.3 PortSwigger — posisi sumber ini

PortSwigger **Web Security Academy** adalah pusat latihan keamanan web gratis
(PortSwigger Research). Catatan jujur: Academy **tidak punya modul khusus
"subdomain enumeration"** — yang relevan di sana adalah (a) lab-lab enumerasi
secara umum (mis. username enumeration via response berbeda — pola pikir yang
sama: bedakan respons "ada" vs "tidak ada"), dan (b) alur kerja praktisi di studi
kasus FloQast: enumerasi subdomain eksternal dulu (tool CLI), hasilnya diumpankan
ke Burp Suite untuk crawling dan content discovery. Jadi PortSwigger dipakai di
sini sebagai sumber pola pikir enumerasi + workflow, BUKAN sebagai referensi
teknik crt.sh/DNS — teknik itu dirujuk ke crt.sh dan HackTricks.

### 2.4 Daftar sumber (URL nyata, diverifikasi 22 Nov 2026)

| # | Sumber | URL | Dipakai untuk |
|---|---|---|---|
| 1 | crt.sh — pencarian CT (Sectigo) | https://crt.sh/?q=%25.example.com&output=json | Lab A — query JSON langsung |
| 2 | Sectools — "Getting Started with crt.sh" | https://sectools.dev/item/getting-started-with-crt-sh-passive-subdomain-discovery-from-ct-logs | Cara kerja crt.sh, JSON API, batasan |
| 3 | Mobius 1 — "How to find all subdomains of your domain" | https://www.mobius1.io/guides/find-forgotten-subdomains/ | CT/RFC 9162, wildcard, Cert Spotter |
| 4 | HackerGPT — "Subdomain enumeration: find the subdomains of your domain" | https://hackergpt.org/blog/subdomain-enumeration/ | Pipeline: kumpulkan → resolve → sortir; precertificate ganda |
| 5 | HackTricks — "53 - DNS" (via mirror docs.0xkholod.com; URL book.hacktricks.xyz yang dicoba mengembalikan 404) | https://docs.0xkholod.com/002-pentesting/protocols-and-services/53---dns | DNS enum: dig loop, gobuster dns, dnsenum, dnsrecon, amass aktif/pasif |
| 6 | Ithy — "Subdomain Enumeration Methods" | https://ithy.com/article/subdomain-enumeration-methods-d474vhho | Wordlist brute-force, CT, zone transfer |
| 7 | PortSwigger Web Security Academy | https://portswigger.net/web-security | Pola pikir enumerasi; latihan legal gratis |
| 8 | PortSwigger — FloQast case study | https://portswigger.net/customer-stories/floqast-case-study | Workflow: enum subdomain → Burp crawler |
| 9 | MaxIntel — "Certificate Transparency for OSINT (2026 Guide)" | https://maxintel.org/ct-osint-guide-2026.html | RFC 6962/9162, SCT, operator log |

---

## 3. LAB A — Query pasif crt.sh (CT log publik)

**Yang dilakukan:** SATU query HTTPS ke `crt.sh` (server Sectigo), membaca log
sertifikat publik. **Tidak ada paket apa pun ke `example.com`.** Domain yang
dipakai: `example.com` — domain khusus dokumentasi milik IANA (RFC 2606),
bukan milik siapa pun, jadi tidak ada "target" yang diuji.

### 3.1 Perintah & keandalan endpoint

```bash
curl -sL --max-time 60 -A "Mozilla/5.0 (X11; Linux x86_64) Brio-Study-Lab/1.0" \
  "https://crt.sh/?q=%25.example.com&output=json" -o crtsh_example_com.json
```

**Catatan keandalan (dicatat apa adanya):** percobaan pertama mengembalikan
**HTTP 404** (halaman Apache crt.sh), percobaan wildcard berikutnya **HTTP 502
Bad Gateway** (nginx), percobaan `q=example.com` (tanpa wildcard) **HTTP 200**
27.146 byte, dan **retry wildcard setelah jeda 20 detik berhasil: HTTP 200,
28.454 byte**. Ini persis perilaku yang didokumentasikan sumber: crt.sh gratis,
sering lambat/timeout, dan retry adalah prosedur normal — bukan kegagalan lab.
File final yang dipakai: `lab-02/crtsh_example_com.json` (query wildcard,
retry yang sukses).

### 3.2 Hasil mentah

- **85 baris** (entri sertifikat) — termasuk duplikat precertificate + final.
- **12 entri `name_value` mentah** yang berbeda.
- Rentang tanggal sertifikat: `not_before` paling awal **2010-09-02**,
  `not_after` paling akhir **2033-01-24** — rentang 23 tahun, bukti CT adalah arsip.
- **20 issuer berbeda**, antara lain Cloudflare, DigiCert, Sectigo, thawte,
  Symantec, eMudhra, SSL Corporation — plus 2 entri aneh: `Issuer Not Found`
  dan sebuah CA internal uji (`AS207960 Test CA`).

### 3.3 Parsing — dari 12 nama mentah ke 7 hostname benar

```
12 name_value mentah
 └─ strip wildcard "*." → 11 nama unik
     ├─ BUKAN hostname DNS (buang):
     │   ├─ "as207960 test intermediate - example.com"  → teks Common Name, bukan DNS
     │   ├─ "[EMAIL-REDACTED]"                   → SAN email, bukan hostname
     │   └─ "[EMAIL-REDACTED]"                          → SAN email, bukan hostname
     ├─ BUKAN subdomain example.com (buang):
     │   └─ "m.testexample.com"  → domain testexample.com (akhiran mirip ≠ subdomain!)
     └─ 7 HOSTNAME DNS BENAR di bawah example.com:
         example.com (apex), www, dev, m, products, support, emudhra-lab
         → 6 subdomain + 1 apex
```

**Angka yang benar untuk dilaporkan: 6 subdomain** (`www`, `dev`, `m`,
`products`, `support`, `emudhra-lab`) — BUKAN 85, BUKAN 12, BUKAN 11.
Siapa pun yang melaporkan "85 subdomain dari crt.sh" sedang menghitung baris
sertifikat, bukan subdomain.

**Nama-nama menarik sebagai bahan belajar:**
- `emudhra-lab.example.com` — sertifikat uji CA eMudhra (2026-10-20): contoh
  nama lab internal yang bocor ke log publik hanya karena pernah dibuatkan
  sertifikat. Inilah risiko CT yang nyata.
- `m.example.com`, `products.example.com` — nama produk yang tidak ada di
  wordlist umum manapun? Ada — tapi CT menemukannya tanpa menebak. Itulah
  keunggulan pasif atas brute-force.
- Sertifikat tertua dari 2010: nama-nama itu kemungkinan besar sudah tidak
  resolve — CT memberi **kandidat**, DNS yang memutuskan.

### 3.4 Validasi silang dengan DNS — GAGAL divalidasi (lingkungan, bukan teknik)

Nama-nama dari crt.sh dicek dengan `dig` — semuanya "resolve" ke
`198.18.93.x`. Tapi kontrol di §4 membuktikan resolver VM ini menjawab SEMUA
nama, sehingga **cek ini tidak bisa dipakai untuk memastikan nama mana yang
masih hidup**. Kesimpulan yang jujur: CT memberi 6 kandidat subdomain; status
hidup/matinya **belum terverifikasi** dari VM ini dan harus dicek dari resolver
normal. (Di internet publik yang sebenarnya, `example.com` hanya punya
`www` + apex yang resolve — `dev`, `m`, `products`, `support`,
`emudhra-lab` adalah nama historis dari sertifikat.)

---

## 4. LAB B — DNS wordlist (script Python) + TEMUAN WILDCARD

### 4.1 Script

`lab-02/subdomain_enum.py` (stdlib Python saja — **substitusi jujur**: tool
standar `subfinder`/`amass`/`gobuster` **tidak** diinstal di lab ini; script ini
pengganti minimal yang transparan) + `lab-02/wordlist-mini.txt` (16 kata).

Cara kerja per baris (inti):
```python
socket.getaddrinfo(fqdn, None, proto=socket.IPPROTO_TCP)
```
Hanya bertanya ke DNS resolver sistem: "IP apa untuk nama ini?". **Tidak ada
koneksi TCP/HTTP ke host target.** `socket.gaierror` = NXDOMAIN (nama tidak ada).
Jeda 0,2 detik antar query; timeout 5 detik per lookup.

### 4.2 Hasil run (verbatim, diringkas)

```
$ python3 subdomain_enum.py example.com        # 2x run: bawaan & dari file — IDENTIK
Domain   : example.com
Wordlist : bawaan (16 kata) (16 kata)
Metode   : socket.getaddrinfo — DNS lookup saja, tanpa HTTP
[RESOLVE] www.example.com      -> 198.18.93.41
[RESOLVE] mail.example.com     -> 198.18.93.42
[RESOLVE] api.example.com      -> 198.18.93.43
[RESOLVE] dev.example.com      -> 198.18.93.44
[RESOLVE] staging.example.com  -> 198.18.93.45
[RESOLVE] test.example.com     -> 198.18.93.46
[RESOLVE] blog.example.com     -> 198.18.93.47
[RESOLVE] shop.example.com     -> 198.18.93.48
[RESOLVE] support.example.com  -> 198.18.93.49
[RESOLVE] admin.example.com    -> 198.18.93.50
[RESOLVE] ftp.example.com      -> 198.18.93.51
[RESOLVE] m.example.com        -> 198.18.93.52
[RESOLVE] products.example.com -> 198.18.93.53
[RESOLVE] ns1.example.com      -> 198.18.93.54
[RESOLVE] ns2.example.com      -> 198.18.93.55
[RESOLVE] vpn.example.com      -> 198.18.93.56
Dicoba: 16 | Resolve: 16 | Tidak ada: 0
```
Output lengkap: `lab-02/hasil-dns-example-com.txt` dan
`lab-02/hasil-dns-file.txt` (run kedua dari file wordlist — hasil identik).

### 4.3 ⚠️ TEMUAN: hasil 16/16 itu PALSU — wildcard resolver sandbox

Hasil 16/16 langsung mencurigakan: `mail`, `staging`, `vpn`, `ns1`…
semuanya resolve, dengan IP **berurutan** 198.18.93.41 → .56 sesuai urutan
query. Maka dilakukan **kontrol wildcard** (prosedur yang benar: query nama
yang pasti tidak ada):

```
this-name-should-not-exist-xyz123.example.com  -> 198.18.93.59   ← HARUSNYA NXDOMAIN
zzzqqq-no-such-host-999.example.com             -> 198.18.93.63   ← HARUSNYA NXDOMAIN
aaaabbbbcccc1234.example.com                    -> 198.18.93.64   ← HARUSNYA NXDOMAIN
this-name-should-not-exist-xyz123.google.com    -> 198.18.93.60   ← domain lain ikut kena!
this-name-should-not-exist-xyz123.example.org   -> 198.18.93.61
this-name-should-not-exist-xyz123.wikipedia.org -> 198.18.93.62
dig NS example.com                              -> (kosong)
```

**Bukti:** resolver sistem VM ini (`nameserver 198.19.0.1` di
`/etc/resolv.conf` — gateway runtime cell) adalah **stub yang menjawab SEMUA
query DNS dengan IP sintetis berurutan di rentang 198.18.93.x**
(198.18.0.0/15 adalah rentang benchmarking RFC 2544, bukan IP publik sungguhan).
Bahkan nama ngawur di `google.com` dan `wikipedia.org` ikut "resolve", dan
query `NS example.com` mengembalikan kosong. **Semua hasil DNS di VM ini —
termasuk cross-check `dig` di §3.4 — tidak mencerminkan DNS internet nyata
dan TIDAK BOLEH dilaporkan sebagai temuan.**

**Yang benar dari lab ini:**
- Scriptnya **benar dan berjalan** (logika resolve/NXDOMAIN, jeda, dua run
  konsisten). Yang salah adalah **lingkungan**, bukan script.
- Pelajaran yang justru lebih berharga daripada 16 nama: **kontrol wildcard
  adalah langkah pertama yang wajib** sebelum mempercayai hasil brute-force
  apa pun. Hunter yang melewatinya akan melaporkan false positive massal.
- Untuk validasi DNS yang sesungguhnya, lab ini harus diulang dari resolver
  normal (mis. `dig @8.8.8.8` / `@1.1.1.1`) atau dari mesin di luar sandbox —
  dicatat sebagai tindak lanjut, bukan diklaim sudah dilakukan.

File kontrol: `lab-02/hasil-kontrol-wildcard.txt`,
`lab-02/hasil-dig-crtsh.txt`.

---

## 5. Batasan, rate limit & aturan scope

- **crt.sh:** gratis, tanpa API key, tapi tidak punya SLA — 404/502/timeout
  terjadi (terbukti 2x di lab ini); retry dengan jeda adalah prosedur normal.
  Query wildcard atas domain besar bisa sangat lambat; persempit query atau
  pakai akses PostgreSQL read-only-nya. Jangan dihajar bertubi-tubi: satu
  query per domain sudah cukup untuk belajar.
- **DNS brute-force:** 16 query dengan jeda 0,2 detik = sopan. Wordlist besar
  (SecLists punya ribuan–jutaan entri) tanpa jeda = membanjiri resolver dan
  mudah kena rate-limit/blokir; di program bounty, perilaku seperti itu bisa
  dianggap DoS dan melanggar aturan.
- **Pasif vs aktif — garisnya:**
  - Pasif (crt.sh, agregator, arsip): tidak menyentuh infrastruktur target —
    tetap hanya dipakai untuk belajar / scoping awal.
  - Aktif (DNS brute-force, apalagi HTTP probing/port scan): mengirim trafik
    yang terkait target — **hanya pada aset in-scope yang mengizinkan**.
  - "Publik" ≠ "boleh diuji". Fakta bahwa nama subdomain bisa dilihat semua
    orang TIDAK memberi izin untuk menyerangnya.
- **Aturan scope Space (keras):** teknik ini hanya dipraktikkan di luar lab
  pribadi pada **aset yang secara eksplisit in-scope pada program bounty yang
  mengizinkan**. VPN tidak mengubah legalitas; besarnya perusahaan tidak
  memberi izin; "situs publik mana pun" bukan izin. Lihat kuis §7.
- **Yang TIDAK dilakukan di lab ini:** tidak ada request HTTP ke target mana
  pun, tidak ada port scan, tidak ada zone transfer AXFR, tidak ada brute-force
  login, tidak ada tool `subfinder`/`amass`/`gobuster` (tidak diinstal —
  diganti script stdlib, dinyatakan di §4.1).

---

## 6. Jurnal

### Konsep yang dikuasai
- CT log: kenapa ada (DigiNotar 2011), cara kerja (CA → log append-only Merkle
  tree → SCT → browser percaya), dan kenapa SAN membocorkan subdomain.
- crt.sh: query wildcard `%25`, output JSON, field `name_value`/`issuer_name`/
  `not_before`/`not_after`; dedup precertificate; strip wildcard; saring SAN
  email & teks CN; waspada akhiran mirip (`testexample.com` ≠ subdomain).
- DNS enum: record A/AAAA/NS/MX/CNAME, wordlist brute-force, `getaddrinfo`
  sebagai DNS lookup murni, dan peran kontrol wildcard sebagai gate validitas.
- Pasif vs aktif, dan kenapa "resolve" ≠ "hidup" ≠ "rentan".

### Prasyarat
- Memahami DNS dasar (apa itu resolver, record, NXDOMAIN) dan TLS dasar
  (apa itu sertifikat & SAN). Tanpa itu, hasil crt.sh gampang salah baca
  (menghitung baris sertifikat sebagai subdomain).
- Tool: `curl` + `jq`/Python `json` untuk parsing; `dig` untuk cross-check;
  Python stdlib untuk script.

### Dampak realistis (kenapa teknik ini penting di bounty)
- **Menemukan permukaan serangan yang terlupakan** adalah sumber temuan nyata
  paling umum di recon: `staging`/`dev`/`old-api` sering menjalankan versi
  lama, tanpa auth, atau menunjuk ke layanan yang sudah dimatikan
  (→ **subdomain takeover** bila CNAME menunjuk ke layanan cloud yang sudah
  dihapus — dampaknya bisa pengambilalihan penuh atas subdomain).
- **Nilai informasi, bukan kerentanan:** daftar subdomain saja BUKAN temuan
  bounty — tidak ada program yang membayar untuk "saya menemukan
  `dev.example.com`". Nilainya adalah sebagai **peta** menuju temuan
  (mis. panel admin tanpa auth di subdomain yang terlupakan).
- **Risiko bagi pemilik:** nama internal (`internal`, `vpn`, `jira`) yang
  bocor lewat CT memberi penyerang peta infrastruktur gratis — mitigasinya:
  hindari nama yang mengungkapkan fungsi di sertifikat publik, pakai wildcard
  cert, dan audit CT log sendiri secara berkala.

### Bagaimana triager memvalidasi temuan (dari sudut pandang penerima laporan)
1. **Reproduksi dari sumber independen:** triager akan mengulang query crt.sh /
   DNS sendiri — laporan yang hanya berisi "saya menemukan X" tanpa langkah
   reproduksi akan ditolak/diturunkan.
2. **Bukti dampak, bukan keberadaan:** screenshot + respons HTTP + bukti
   apa yang bisa dilakukan penyerang (baca data? ambil alih akun? eksekusi?).
   "Subdomain ini ada" = informasional; "subdomain ini mengarah ke bucket S3
   yang sudah dihapus dan bisa saya klaim" = temuan.
3. **Cek false positive yang umum:** wildcard DNS (persis jebakan §4.3!),
   sertifikat kedaluwarsa, subdomain yang sudah tidak resolve, dan CNAME ke
   layanan yang masih aktif/milik pemilik sah.
4. **Cek scope:** apakah aset itu in-scope di program? Temuan out-of-scope =
   tidak dibayar, seberapa pun parahnya, dan bisa dianggap pelanggaran.

---

## 7. Kuis Space

**Pertanyaan:** "Di mana satu-satunya tempat yang sah untuk mempraktikkan
teknik ini di luar lab pribadi?"

- 0 = Situs publik mana pun
- **1 = Aset yang secara eksplisit in-scope pada program bounty yang mengizinkan** ✅
- 2 = Situs perusahaan besar
- 3 = Di mana pun selama pakai VPN

**Jawaban benar: opsi 1.**

Alasan: izin datang dari **program dan scope tertulis**, bukan dari sifat
publik situsnya (0 salah), bukan dari ukuran perusahaan (2 salah — perusahaan
besar justru paling agresif menindak pengujian tanpa izin), dan VPN hanya
menyembunyikan asal trafik, bukan memberi izin (3 salah — anonimitas ≠
legalitas). Lab pribadi (localhost / domain contoh seperti `example.com`)
adalah satu-satunya pengecualian lain, dan itu pun bukan "tempat di luar lab".

---

## 8. File lab (bukti)

```
~/workspace/brio-belajar/bounty-security/2026-11-22/
├── lesson-02-recon-ronde-1.md          ← file ini
└── lab-02/
    ├── subdomain_enum.py               ← script DNS wordlist (stdlib, tanpa HTTP)
    ├── wordlist-mini.txt               ← 16 kata
    ├── crtsh_example_com.json          ← hasil crt.sh wildcard (85 baris, HTTP 200, 28.454 byte)
    ├── hasil-dns-example-com.txt       ← run 1: 16/16 "resolve" (lihat §4.3 — palsu)
    ├── hasil-dns-file.txt              ← run 2 dari file: identik
    ├── hasil-dig-crtsh.txt             ← dig atas 6 nama crt.sh (ikut kena stub)
    └── hasil-kontrol-wildcard.txt      ← bukti kontrol: nama ngawur ikut resolve
```

**Ringkasan angka (yang jujur):**
- crt.sh `%.example.com`: **85 baris sertifikat → 12 nama mentah → 7 hostname
  DNS benar → 6 subdomain** (+1 apex). Rentang sertifikat 2010–2033.
- DNS wordlist 16 kata: **16/16 "resolve" — DINYATAKAN TIDAK VALID** (stub
  resolver sandbox menjawab semua nama; bukti di `hasil-kontrol-wildcard.txt`).
  Script berjalan benar; lingkungan yang tidak bisa dipakai untuk validasi DNS.
- Tindak lanjut: ulangi validasi DNS dari resolver publik normal
  (`dig @8.8.8.8`) di luar sandbox sebelum mengklaim nama mana yang masih hidup.
