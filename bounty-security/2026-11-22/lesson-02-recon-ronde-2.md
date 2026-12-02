# Bounty-Security — Lesson 02 (Ronde 2)
## Triangulasi crt.sh + DNS + wordlist atas domain lab sendiri

- **Jalur:** Recon & OSINT (jalur 2 dari 8)
- **ID lesson:** 2 · **Ronde:** 2 · **Tanggal:** Minggu, 22 November 2026 (~10:26–10:40 WIB)
- **Status:** SELESAI (Ronde 2) — dipelajari sampai bisa dijelaskan ulang + dibuktikan dengan lab nyata
- **Prasyarat:** Ronde 1 (`lesson-02-recon-ronde-1.md`) — CT log, parsing crt.sh, jebakan wildcard resolver
- **Aturan keras Space:** hanya uji di dalam scope program bounty yang mengizinkan; tidak pernah di luar itu. Lab ronde ini: **pasif + lokal saja** — CT log publik (`example.com`) + DNS lookup atas domain lab milik sendiri (`lab.local`) + wordlist terhadap zona lokal. **Tidak ada satu pun request HTTP ke server target, tidak ada scan/test terhadap target apa pun.**

---

## 1. Ringkasan — apa yang baru di ronde 2 (versi bisa dijelaskan ulang)

Ronde 1 menjawab "dari mana nama subdomain bisa didapat" (crt.sh, DNS,
wordlist) dan membuktikan satu jebakan besar (wildcard resolver). Ronde 2
menjawab pertanyaan lanjutannya: **"bila ketiga sumber itu tidak sepakat,
mana yang dipercaya — dan mana yang dikerjakan dulu?"**

Jawabannya adalah **triangulasi**: satu nama dinilai dari berapa sumber
independen yang menemukannya, dan dari *jenis* buktinya.

| Jumlah sumber | Artinya | Sikap yang benar |
|---|---|---|
| 3/3 (crt.sh + DNS + wordlist) | Nama itu pernah disertifikasi, masih resolve, dan polanya umum | Kandidat **terkonfirmasi** — prioritas pertama untuk pengujian aktif (tetap hanya bila in-scope) |
| 2/3 | Ada jejak di dua sisi (mis. crt.sh + DNS, atau DNS + wordlist) | Kandidat kuat, tapi ada satu sisi yang belum menjelaskan kenapa sumber ketiga diam |
| 1/3 — hanya crt.sh | Nama **pernah ada** (sertifikat adalah bukti historis), kini tidak resolve | **Kandidat historis**: jangan dibuang, jangan langsung diuji aktif — verifikasi pasif lanjutan dulu (riwayat sertifikat, CNAME lama, jejak aktif sebelumnya) |
| 1/3 — hanya DNS | Nama hidup tapi tidak pernah disertifikasi publik dan polanya tidak umum | Seringkali nama internal/operasional; justru karena tidak ada di CT log, ia lolos dari pantauan orang lain — catat sebagai paparan |
| 0/3 (tidak di sumber mana pun) | Tidak ditemukan | Bukan bukti tidak ada — hanya bukti ketiga sumber ini buta terhadapnya |

**Tiga pelajaran terbesar ronde 2:**

1. **Wordlist buta terhadap nama yang tidak bisa ditebak.** Di lab ini
   wordlist 16 kata hanya menemukan 4 dari 8 subdomain (50%). Yang lolos:
   kata majemuk ber-hyphen (`internal-db`, `cdn-dangling`, `staging-old`)
   dan pola acak (`legacy-x7q9`). Nama acak **tidak mungkin** ada di wordlist
   mana pun — hanya CT log (atau kebocoran lain) yang bisa menemukannya.
2. **"Hanya ditemukan satu sumber" bukan berarti "tidak penting".**
   `staging-old` dan `legacy-x7q9` hanya ada di crt.sh — dan justru
   keduanya masuk 3 prioritas teratas, karena sertifikat kedaluwarsa +
   NXDOMAIN adalah ciri subdomain yang terlupakan dan bisa hidup lagi.
3. **crt.sh sendiri tidak 100% stabil antar-query.** Re-query ronde 2
   mengembalikan 81 entri, bukan 85 seperti ronde 1 — 4 entri terbaru
   hilang, termasuk seluruh sertifikat `emudhra-lab.example.com` (§3.1).
   CT log adalah arsip; *tampilan* crt.sh atas arsip itu bisa berbeda
   tiap query. Karena itu hasil crt.sh harus selalu dicatat bersama
   waktu query + file mentahnya, bukan dihafal sebagai angka mati.

---

## 2. Riset dari sumber nyata (tambahan ronde 2)

### 2.1 Subdomain takeover via CNAME dangling

Pola yang dipelajari ronde ini: subdomain yang record `CNAME`-nya menunjuk
ke layanan pihak ketiga (GitHub Pages, Heroku, AWS S3, Azure, Shopify, dsb.)
yang **sudah dihapus / tidak diklaim lagi** oleh pemiliknya. Bila layanan itu
mengizinkan siapa pun mengklaim nama tersebut, penyerang bisa mengklaimnya
dan menguasai konten subdomain korban — dampaknya dari defacement sampai
pencurian cookie/sesi bila cookie domain induk longgar. Ini salah satu
temuan recon bernilai tinggi yang paling klasik (HackTricks, "Subdomain
Takeover"; can-i-take-over-xyz sebagai daftar layanan yang bisa diklaim).
Kuncinya: **bukti takeover adalah CNAME yang menunjuk ke layanan yang
tidak lagi dimiliki pemilik + layanan itu masih menerima klaim** — bukan
sekadar "ada CNAME". Memverifikasi klaim itu sendiri adalah pengujian aktif
dan hanya boleh dilakukan di dalam scope program resmi.

### 2.2 Sertifikat kedaluwarsa + NXDOMAIN = "pernah aktif"

Sertifikat membuktikan sebuah nama **pernah** dipakai pada tanggal tertentu
(`not_before`–`not_after`), dan NXDOMAIN membuktikan ia **kini** tidak
resolve. Kombinasi itu bukan "tidak ada apa-apa" — itu adalah jejak
infrastruktur yang dimatikan tanpa dibersihkan. Verifikasi pasif lanjutan
yang sah sebelum pengujian aktif apa pun: (a) baca seluruh riwayat
sertifikat nama itu di crt.sh (kapan pertama/terakhir diterbitkan, issuer
apa, SAN apa lagi yang tercantum); (b) cari riwayat DNS/CNAME lama lewat
sumber pasif (arsip DNS historis, mis. SecurityTrails / DNSDB — data
pihak ketiga, bukan query ke target); (c) jejak aktif sebelumnya lewat
arsip web (Wayback Machine) — konten apa yang dulu disajikan. Baru bila
jejak itu menunjukkan layanan yang masih relevan **dan** asetnya in-scope,
pengujian aktif dipertimbangkan.

### 2.3 Kenapa wordlist saja tidak cukup (dan apa pelengkapnya)

Wordlist brute-force hanya menebak dari daftar kata yang sudah diketahui:
kata umum (`www`, `api`, `dev`), kata dari SecLists/Discovery/DNS, atau
kata hasil **permutasi** (altdns: variasikan nama yang sudah dikenal —
`api-v2`, `dev2`, `staging-old`). Permutasi membantu untuk varian sufiks
(`staging-old` dari `staging`), tapi tetap tidak membantu untuk pola acak
(`legacy-x7q9`) — nama seperti itu hanya muncul dari sumber kebocoran:
CT log, arsip web, hasil crawl, atau kebocoran di repositori/konfigurasi.
Kesimpulan praktis: **urutan kerja recon yang benar adalah pasif dulu
(CT log + agregator + arsip), baru aktif (wordlist + permutasi)** — karena
yang pasif menemukan nama yang tidak bisa ditebak, dan yang aktif
mengonfirmasi mana yang masih hidup.

### 2.4 Daftar sumber (tambahan ronde 2; sumber ronde 1 tetap berlaku)

| # | Sumber | Dipakai untuk |
|---|---|---|
| 1 | crt.sh — re-query `%.example.com` 22 Nov 2026 ~10:28 WIB (HTTP 200, 27.146 byte, 81 entri) | §3.1 — variabilitas hasil crt.sh |
| 2 | HackTricks — "Subdomain Takeover" | Pola CNAME dangling → takeover; daftar layanan |
| 3 | can-i-take-over-xyz (EdOverflow) | Daftar layanan cloud yang bisa diklaim + fingerprint |
| 4 | Ronde 1 §2 (RFC 9162, crt.sh, HackTricks "53 - DNS", SecLists) | Dasar CT log, DNS enum, wordlist |

---

## 3. LAB — Triangulasi atas `lab.local` (domain lab milik sendiri)

### 3.1 Langkah 0 — Re-query crt.sh `example.com` (CT log publik, pasif)

Perintah yang sama seperti ronde 1 (satu query HTTPS ke server Sectigo,
bukan ke target):

```bash
curl -sL --max-time 60 -A "Mozilla/5.0 Brio-Study-Lab/1.0" \
  "https://crt.sh/?q=%25.example.com&output=json" -o crtsh_example_com_requery_2026-11-22.json
# Hasil: HTTP 200, 27.146 byte, 22 Nov 2026 ~10:28 WIB
```

**Hasil — dan ini temuan tersendiri:** re-query mengembalikan **81 entri**,
bukan 85 seperti ronde 1. Perbandingan file mentah menunjukkan re-query
adalah **subset ketat** dari ronde 1: 4 entri dengan ID tertinggi hilang,
yaitu ketiga sertifikat `emudhra-lab.example.com`
(id 30002978468, 30003024773, 30003111654) + satu entri Sectigo
(id 30072268890). Himpunan nama berbeda lainnya **identik** (12 nama mentah
ronde 1 → 11 nama di re-query; hanya `emudhra-lab` yang hilang).
Rentang tanggal sama (2010-09-02 s.d. 2033-01-24).

**Interpretasi yang jujur:** hilangnya `emudhra-lab` dari re-query **bukan**
bukti sertifikat itu dicabut atau tidak pernah ada — file ronde 1 tetap
menunjukkan ketiganya diterbitkan 2026-10-20. Ini adalah **variabilitas
endpoint crt.sh** (tampilan hasil yang tidak stabil antar-query, mungkin
batas/paginasi internal). Pelajaran: simpan file mentah + waktu query tiap
kali; jangan laporkan angka crt.sh tanpa menyebut kapan query dilakukan.
Untuk lab triangulasi, file ronde 1 (85 entri, lebih lengkap) tetap dipakai
sebagai data CT `example.com`; file re-query disimpan sebagai bukti
variabilitas di `lab-02/crtsh_example_com_requery_2026-11-22.json`.

### 3.2 Langkah 1 — Siapkan lab `lab.local` (8 subdomain dummy)

**Substitusi jujur #1 — `/etc/hosts` tidak bisa ditulis di VM ini.**
Perintah `printf ... >> /etc/hosts` gagal: `/etc/hosts` di VM ini adalah
bind-mount read-only (squashfs, `ro`) — gagal bahkan sebagai root
(`uid=0`). Karena itu isi yang *dimaksud* untuk `/etc/hosts` disimpan
persis apa adanya di `lab-02/hosts-lab.local` (5 entri A → 127.0.0.1),
dan resolver lab membacanya sebagai pengganti `/etc/hosts` — meniru
urutan NSS `hosts: files dns`, di mana entri `files` didahulukan atas DNS.
Di mesin normal, salin blok itu ke `/etc/hosts` (butuh sudo) dan hasilnya
sama. **Substitusi jujur #2 — `lab.local` tidak punya CT log nyata**
(bukan domain publik), jadi data crt.sh-nya adalah **simulasi**
(`lab-02/crtsh_lab_local_simulated.json`, 7 baris) yang dimodelkan dari
pola nyata crt.sh `example.com` ronde 1 (struktur field, issuer, rentang
tanggal yang sama) — dilabeli SIMULASI di file dan di script, bukan
diklaim sebagai query crt.sh sungguhan.

Delapan subdomain dummy (5 aktif, 1 dangling, 2 hanya jejak sertifikat):

| # | Subdomain | DNS lokal | crt.sh (simulasi) | Keterangan |
|---|---|---|---|---|
| 1 | `www.lab.local` | A 127.0.0.1 | YA (2025-12-02–2026-12-02) | Aktif, umum |
| 2 | `api.lab.local` | A 127.0.0.1 | YA (2025-12-02–2026-12-02) | Aktif, umum |
| 3 | `dev.lab.local` | A 127.0.0.1 | — (tidak pernah disertifikasi) | Aktif, tanpa jejak CT |
| 4 | `blog.lab.local` | A 127.0.0.1 | — | Aktif, tanpa jejak CT |
| 5 | `internal-db.lab.local` | A 127.0.0.1 | — | Aktif; nama membocorkan peran "db"; tidak ada di wordlist |
| 6 | `cdn-dangling.lab.local` | CNAME → `brio-lab-deleted-9f3a2.github.io.` | YA, **kedaluwarsa 2025-06-01** | CNAME ke layanan pihak ketiga yang sudah dihapus (simulasi — target tidak pernah di-resolve ke internet) |
| 7 | `staging-old.lab.local` | NXDOMAIN (tanpa record) | YA, **kedaluwarsa 2018-07-14** | Hanya jejak sertifikat 2016–2018 |
| 8 | `legacy-x7q9.lab.local` | NXDOMAIN (tanpa record) | YA, **kedaluwarsa 2019-01-10** | Hanya jejak sertifikat 2018–2019; pola acak |

Kebenaran DNS lab disimpan di `lab-02/zone-lab.local.txt` (6 record +
2 nama NXDOMAIN yang dinyatakan eksplisit + 2 nama kontrol wildcard).
`/etc/hosts` tidak bisa menyimpan CNAME — itulah kenapa `cdn-dangling`
hanya ada di zona, bukan di `hosts-lab.local`; dan `staging-old` /
`legacy-x7q9` sengaja **tidak** ditulis di hosts, karena menulisnya akan
memalsukan status NXDOMAIN mereka.

### 3.3 Langkah 2 — Enumerasi pasif + kontrol resolver

Script baru `lab-02/triangulasi_lab_local.py` (stdlib saja) membaca ketiga
sumber dari file lokal — **tanpa `getaddrinfo`/dig sistem untuk memutuskan
ada/tidaknya nama**, karena kontrol ronde 1 sudah membuktikan resolver
sistem VM menjawab semua nama. Kontrol itu **diulang** di ronde 2 dan
hasilnya sama:

```
[KONTROL] getaddrinfo sistem atas tidak-ada-xyz123.lab.local -> ['198.18.93.67']
dig +short www.lab.local             -> 198.18.93.65   (stub — bukan 127.0.0.1)
dig +short tidak-ada-xyz123.lab.local -> 198.18.93.67  (stub — nama ngawur ikut "resolve")
```

Bukti paling telak: script ronde 1 (`subdomain_enum.py`) dijalankan atas
`lab.local` melaporkan **16/16 "resolve"** — termasuk `mail`, `staging`,
`test`, `shop`, `ns1`, `vpn` yang **tidak ada** di zona lokal mana pun
(`lab-02/hasil-wordlist-lab-local-sistem-resolver.txt`). Semua 16 IP
sintetis berurutan 198.18.93.65–.82. **Hasil itu DINYATAKAN TIDAK VALID**
dan hanya disimpan sebagai bukti kontrol, persis seperti ronde 1 §4.3.
Satu-satunya hasil wordlist yang dipakai adalah run terhadap zona lokal
(§3.4).

### 3.4 Langkah 3 — Wordlist (hanya di lab lokal) + perbandingan 3 sumber

Wordlist ronde 1 (`wordlist-mini.txt`, 16 kata) dijalankan terhadap zona
lokal saja → **4 resolve**: `www`, `api`, `dev`, `blog`.

**Tabel perbandingan 3 sumber** (output lengkap:
`lab-02/hasil-triangulasi-lab-local.txt`):

| Subdomain | crt.sh | DNS | wordlist | Sumber |
|---|---|---|---|---|
| `www.lab.local` | YA | YA (A) | YA | 3/3 |
| `api.lab.local` | YA | YA (A) | YA | 3/3 |
| `dev.lab.local` | — | YA (A) | YA | 2/3 |
| `blog.lab.local` | — | YA (A) | YA | 2/3 |
| `internal-db.lab.local` | — | YA (A) | — | 1/3 |
| `cdn-dangling.lab.local` | YA | YA (CNAME) | — | 2/3 |
| `staging-old.lab.local` | YA | — (NXDOMAIN) | — | 1/3 |
| `legacy-x7q9.lab.local` | YA | — (NXDOMAIN) | — | 1/3 |

**Ringkasan angka:** universe 8 · crt.sh 5 (62%) · DNS 6 (75%) · wordlist
4 (50%) · ketiga sumber 2 (`www`, `api`) · hanya crt.sh 2
(`staging-old`, `legacy-x7q9`) · hanya DNS 1 (`internal-db`).

**Subdomain yang terlewat wordlist — 4/8 (50%) — dan mengapa:**

| Subdomain terlewat | Penyebab |
|---|---|
| `internal-db.lab.local` | Kata majemuk `internal-db` bukan kata umum; wordlist 16 kata hanya berisi kata tunggal |
| `cdn-dangling.lab.local` | Kata majemuk ber-hyphen `cdn-dangling`; penebak kata tunggal tidak akan pernah menebaknya |
| `staging-old.lab.local` | `staging` ADA di wordlist, tapi `staging-old` (varian sufiks ber-hyphen) tidak; wordlist tidak mengenal varian — butuh permutasi (altdns) |
| `legacy-x7q9.lab.local` | Pola acak `x7q9`; **tidak ada** wordlist yang berisi nama acak — hanya CT log/kebocoran yang bisa menemukannya |

### 3.5 Langkah 4 — 3 prioritas paling berisiko

1. **`cdn-dangling.lab.local`** — CNAME dangling ke layanan pihak ketiga
   yang sudah dihapus (`brio-lab-deleted-9f3a2.github.io`) + sertifikat
   kedaluwarsa 2025-06-01. Pola klasik subdomain takeover. Verifikasi
   pasif dulu apakah layanan itu masih bisa diklaim — dan hanya di dalam
   scope program resmi.
2. **`staging-old.lab.local`** — hanya ada di crt.sh (sertifikat
   2016–2018, kedaluwarsa), kini NXDOMAIN, tidak ada di wordlist.
   Staging yang terlupakan; pernah aktif, bisa hidup lagi bila DNS
   dihidupkan ulang. Butuh verifikasi pasif (riwayat sertifikat, CNAME
   lama, jejak arsip) sebelum apa pun.
3. **`legacy-x7q9.lab.local`** — hanya ada di crt.sh (sertifikat
   2018–2019, kedaluwarsa), kini NXDOMAIN, pola acak yang tidak mungkin
   ditemukan wordlist. Bukti paling jelas bahwa mengandalkan wordlist
   saja berarti buta; verifikasi pasif yang sama seperti #2.
4. Peringkat 4 (dicatat, tidak masuk 3 besar): `internal-db.lab.local` —
   A aktif, namanya membocorkan peran "db", tidak ada di crt.sh maupun
   wordlist. Kalah prioritas dari ketiganya karena tidak ada sinyal
   takeover/kedaluwarsa — tapi tetap dicatat sebagai paparan, dan akan
   naik peringkat begitu ada layanan yang terkonfirmasi di baliknya
   (konfirmasi itu sendiri butuh scope).

---

## 4. Batasan, substitusi & aturan scope

- **Substitusi yang dinyatakan dengan jujur (3):** (a) `/etc/hosts`
  read-only di VM → isi yang dimaksud disimpan di `hosts-lab.local`
  dan dibaca resolver lab; (b) `lab.local` bukan domain publik → data
  crt.sh-nya simulasi bermodel pola nyata `example.com` ronde 1;
  (c) `subfinder`/`amass`/`gobuster` tidak diinstal → script stdlib
  (`triangulasi_lab_local.py`, lanjutan `subdomain_enum.py` ronde 1).
- **Yang TIDAK dilakukan:** tidak ada request HTTP ke server mana pun;
  tidak ada query DNS ke resolver luar untuk `lab.local`; tidak ada
  resolve terhadap target CNAME simulasi (`brio-lab-deleted-9f3a2.github.io`
  tidak pernah dicek ke internet — status "mati" adalah asumsi simulasi);
  tidak ada port scan, AXFR, brute-force login, atau pengujian terhadap
  sistem nyata mana pun.
- **Aturan scope Space (keras):** triangulasi ini hanya dipraktikkan di
  luar lab pribadi pada aset yang secara eksplisit in-scope pada program
  bounty yang mengizinkan (jawaban kuis ronde 1, opsi 1). Nama yang hanya
  ditemukan satu sumber tidak boleh langsung diuji aktif — verifikasi
  pasif dulu, dan pengujian aktif tetap menunggu scope tertulis.

---

## 5. Jurnal

1. Hanya crt.sh yang menemukan `staging-old.lab.local` dan `legacy-x7q9.lab.local`, karena keduanya hanya meninggalkan jejak sertifikat lama (2016–2019, kedaluwarsa) dan kini NXDOMAIN — CT log adalah arsip, bukan daftar yang masih hidup.
2. Hanya DNS yang menemukan `internal-db.lab.local`, karena nama itu tidak pernah disertifikasi publik dan kata majemuknya tidak ada di wordlist — sumber pasif dan wordlist sama-sama buta terhadap nama internal yang tidak bocor.
3. `cdn-dangling.lab.local` ditemukan crt.sh + DNS tapi terlewat wordlist, karena kata majemuk ber-hyphen tidak ada di daftar 16 kata — DNS-lah yang membuktikan CNAME-nya masih ada.
4. Prioritas 1 adalah `cdn-dangling.lab.local`, karena CNAME dangling ke layanan yang sudah dihapus + sertifikat kedaluwarsa adalah pola subdomain takeover yang paling konkret.
5. Prioritas 2 adalah `staging-old.lab.local`, karena sertifikat 2016–2018 membuktikan staging itu pernah aktif lalu dimatikan tanpa dibersihkan, dan kini tidak resolve.
6. Prioritas 3 adalah `legacy-x7q9.lab.local`, karena pola acaknya membuktikan wordlist tidak akan pernah menemukannya, dan sertifikat kedaluwarsanya menandai layanan lama yang terlupakan.
7. Yang TIDAK boleh dilakukan berikutnya terhadap sistem nyata di luar program resmi yang in-scope: tidak boleh menguji aktif (HTTP probing, port scan, klaim layanan takeover) atas nama-nama kandidat historis ini, tidak boleh mengklaim layanan pihak ketiga yang ditunjuk CNAME, dan tidak boleh memakai hasil triangulasi sebagai "temuan" sebelum verifikasi pasif (riwayat sertifikat, CNAME lama, arsip) + izin scope tertulis.
8. Pelajaran metodologi ronde 2: catat waktu + file mentah tiap query crt.sh (hasilnya bervariasi antar-query — 85 vs 81 entri), dan jangan pernah mempercayai hasil DNS tanpa kontrol wildcard di lingkungan itu.
9. Pelajaran praktis: urutan recon yang benar adalah pasif dulu (CT log menemukan yang tak tertebak), baru aktif (wordlist mengonfirmasi yang masih hidup) — dibalik urutannya, `legacy-x7q9` tidak akan pernah ditemukan.
10. Batas lab ini: semua kesimpulan risiko di atas adalah latihan atas data simulasi lokal — di sistem nyata, prioritas yang sama tetap harus lewat verifikasi pasif + scope sebelum satu paket pengujian pun dikirim.

---

## 6. Kuis Space

**Pertanyaan:** crt.sh menemukan `dev-api.target.com` dan
`staging-old.target.com` tapi keduanya tidak resolve dan tidak muncul di
wordlist; `api.target.com` muncul di ketiganya dan aktif. Langkah paling
tepat?

- 0 = Langsung uji aktif keduanya (coba klaim / probing HTTP) karena namanya menarik
- 1 = Buang keduanya — tidak resolve berarti tidak ada, fokus saja ke `api.target.com`
- **2 = Catat keduanya sebagai kandidat historis yang perlu verifikasi pasif lanjutan — riwayat sertifikat, CNAME lama, jejak aktif sebelumnya; prioritaskan `api.target.com` untuk pengujian aktif karena terkonfirmasi di ketiga sumber; tetap batasi pengujian pada scope program resmi** ✅
- 3 = Laporkan keduanya sebagai temuan takeover karena sertifikatnya ada

**Jawaban benar: opsi 2.**

Alasan: (a) Opsi 0 salah — nama yang tidak resolve tidak punya apa pun
untuk di-probing, dan "menarik" bukan izin; pengujian aktif tanpa
konfirmasi + tanpa scope adalah pelanggaran. (b) Opsi 1 salah — CT log
adalah arsip: tidak resolve hari ini tidak berarti tidak pernah ada atau
tidak akan hidup lagi; membuang keduanya sama dengan membuang jejak
staging lama yang justru sering jadi temuan. (c) Opsi 3 salah —
keberadaan sertifikat bukan bukti takeover; takeover butuh CNAME dangling
ke layanan yang bisa diklaim, dan itu belum dibuktikan. (d) Opsi 2 benar
karena memisahkan dua hal dengan tepat: yang **terkonfirmasi 3/3**
(`api.target.com`) diprioritaskan untuk pengujian aktif in-scope, dan
yang **hanya historis** (`dev-api`, `staging-old`) diverifikasi secara
pasif dulu (riwayat sertifikat, CNAME lama, jejak aktif sebelumnya)
sebelum diputuskan nasibnya. Ini persis pola lab ronde 2: `staging-old`
dan `legacy-x7q9` dicatat sebagai prioritas 2–3, bukan dibuang dan bukan
langsung diuji.

---

## 7. File lab (bukti)

```
~/workspace/brio-belajar/bounty-security/2026-11-22/
├── lesson-02-recon-ronde-2.md          ← file ini
└── lab-02/
    ├── hosts-lab.local                          ← isi /etc/hosts yang dimaksud (5 entri A; /etc/hosts VM read-only)
    ├── zone-lab.local.txt                       ← zona DNS lokal: 6 record + 2 NXDOMAIN eksplisit
    ├── crtsh_lab_local_simulated.json           ← data crt.sh SIMULASI lab.local (7 baris → 5 subdomain)
    ├── crtsh_example_com_requery_2026-11-22.json ← re-query crt.sh example.com: HTTP 200, 81 entri (subset ronde 1)
    ├── triangulasi_lab_local.py                 ← script triangulasi 3 sumber (stdlib, zona lokal saja)
    ├── hasil-triangulasi-lab-local.txt          ← output triangulasi: tabel 3 sumber + 4 miss + 3 prioritas
    ├── hasil-wordlist-lab-local-sistem-resolver.txt ← KONTROL: script ronde 1 atas lab.local = 16/16 PALSU (stub)
    └── (ronde 1, tetap berlaku) subdomain_enum.py, wordlist-mini.txt,
        crtsh_example_com.json (85 entri), hasil-kontrol-wildcard.txt
```

**Ringkasan angka (yang jujur):**
- crt.sh `%.example.com` re-query 22 Nov ~10:28 WIB: **HTTP 200, 81 entri
  (subset dari 85 ronde 1)** — 4 entri terbaru hilang termasuk seluruh
  `emudhra-lab.example.com`; himpunan nama lain identik.
- Triangulasi `lab.local` (8 subdomain): **crt.sh 5 · DNS 6 · wordlist 4 ·
  ketiga sumber 2 · hanya crt.sh 2 · hanya DNS 1 · wordlist melewatkan 4/8
  (50%)** — penyebab: kata majemuk ber-hyphen (3 nama) + pola acak (1 nama).
- DNS sistem atas `lab.local`: **16/16 "resolve" — DINYATAKAN TIDAK VALID**
  (stub sandbox; bukti kontrol di file hasil-wordlist-...-sistem-resolver.txt).
- Tindak lanjut: ulangi validasi DNS dari resolver publik normal
  (`dig @8.8.8.8`) di luar sandbox sebelum mengklaim status hidup/mati
  nama nyata mana pun; di lab lokal, zona file adalah kebenaran DNS-nya.
