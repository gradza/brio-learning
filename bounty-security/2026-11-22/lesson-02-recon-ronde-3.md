# Bounty-Security — Lesson 02 (Ronde 3, Mahir)
## Perbandingan 3 metode + deteksi wildcard — bisa dijelaskan ulang & diajarkan

- **Jalur:** Recon & OSINT (jalur 2 dari 8)
- **ID lesson:** 2 · **Ronde:** 3 (Mahir) · **Tanggal:** Minggu, 22 November 2026 (~10:50–11:05 WIB)
- **Status:** SELESAI (Ronde 3) — dipelajari sampai bisa dijelaskan ulang + dibuktikan dengan lab nyata
- **Prasyarat:** Ronde 1 (`lesson-02-recon-ronde-1.md`) — CT log, parsing crt.sh, jebakan wildcard resolver · Ronde 2 (`lesson-02-recon-ronde-2.md`) — triangulasi 3 sumber, CNAME dangling, kandidat historis
- **Aturan keras Space:** hanya uji di dalam scope program bounty yang mengizinkan; tidak pernah di luar itu. Lab ronde ini: **pasif + lokal saja** — CT log publik (`example.com`) + DNS lookup atas domain lab milik sendiri (`lab.local`) + wordlist terhadap zona lokal. **Tidak ada satu pun request HTTP ke server target, tidak ada scan/test terhadap target apa pun.**

---

## 1. Ringkasan — apa yang baru di ronde 3 (versi bisa dijelaskan ulang / diajarkan)

Ronde 1 menjawab "dari mana nama subdomain bisa didapat" dan membuktikan
jebakan wildcard. Ronde 2 menjawab "bila ketiga sumber tidak sepakat, mana
yang dipercaya". Ronde 3 menjawab pertanyaan yang lebih tajam, yang
membedakan orang yang *pernah* melakukan recon dari orang yang *bisa
mengajarkannya*:

1. **Bisakah kamu memprediksi hasilnya SEBELUM menjalankan tool?**
   Ronde 3 memakai **hipotesis pra-registrasi**: prediksi tiap sumber
   ditulis dulu, baru run dilakukan, lalu prediksi dibandingkan dengan
   hasil. Keempat prediksi ronde ini **cocok 100%** (crt.sh, DNS, wordlist,
   NXDOMAIN) — bukan karena labnya mudah ditebak, melainkan karena ronde 1–2
   sudah memberi model mental yang benar tentang tiap sumber. Kalau
   prediksimu meleset, itulah sinyal belajar yang paling jujur: model
   mentalmu yang salah, bukan tool-nya.
2. **Wildcard yang ini LEBIH LICIK dari wildcard buku teks.** Wildcard
   klasik: semua nama resolve ke **satu IP yang sama** — jadi saring
   berdasarkan "IP sama dengan IP wildcard" sudah cukup. Stub resolver di
   VM ini **tidak begitu**: tiap query mendapat IP sintetis **baru yang
   berurutan** (198.18.93.65, .66, … .86). Nama acak `xjksdhf92ks-lab.local`
   → `.83`, `qqqqwwww9999-lab.local` → `.84`, `tidak-ada-xyz123.lab.local`
   → `.67` — ketiganya resolve, tapi ke IP yang **berbeda-beda**. Akibatnya
   aturan saring "IP sama" **meloloskan 12 false positive** di lingkungan
   ini (tidak satu pun dari 16 hit sistem memakai IP wildcard yang
   teramati, `.67/.83/.84`). Gate yang benar adalah: **"apakah nama acak
   ikut resolve?" — bila YA, buang SELURUH run resolver itu**, bukan
   saring per IP. Saring-IP hanya lapis kedua, untuk wildcard klasik.
3. **Anomali ronde 2 ternyata TRANSIEN, bukan penghapusan.** Re-query
   crt.sh ke-3 (22 Nov ~10:51 WIB) mengembalikan **85 entri, 28.454 byte,
   md5 IDENTIK dengan ronde 1** (`575f7734…`) — `emudhra-lab.example.com`
   kembali. Jadi hilangnya 4 entri di ronde 2 (81 entri) adalah variabilitas
   tampilan endpoint crt.sh, bukan pencabutan sertifikat. Pelajaran yang
   makin kuat: **simpan file mentah + md5 + waktu tiap query**; satu angka
   crt.sh tanpa konteks waktu tidak ada artinya.
4. **Prioritas kini memakai SKOR, bukan intuisi.** Tiap sinyal diberi bobot
   eksplisit (CNAME dangling +3, sertifikat kedaluwarsa + NXDOMAIN +2/+1,
   A aktif +1, nama membocorkan peran +1, 3/3 +1) sehingga peringkat bisa
   direproduksi orang lain dari tabel yang sama. Tiga besar seri di skor 3
   — urutannya diputuskan oleh **tie-break yang dinyatakan**: hanya
   `cdn-dangling` yang punya sinyal takeover yang bisa ditindaklanjuti;
   `staging-old` didahulukan atas `legacy-x7q9` karena nama "staging"
   menandai layanan yang mungkin dihidupkan lagi, sementara `legacy-x7q9`
   adalah bukti buta-wordlist.

---

## 2. Riset dari sumber nyata (tambahan ronde 3)

### 2.1 Wildcard DNS klasik vs stub "menjawab semua nama"

Wildcard DNS yang sebenarnya (RFC 1034 §4.3.2) adalah record `*` di zona:
semua nama yang tidak punya record eksplisit dijawab dengan **satu nilai
yang sama**. Deteksi standarnya (HackTricks "53 - DNS", dan semua panduan
recon): query satu nama yang pasti tidak ada, catat IP jawabannya, lalu
**saring semua hasil brute-force yang mengarah ke IP itu**. Prosedur ini
benar — untuk wildcard sungguhan.

Yang ditemukan di VM ini **bukan** wildcard itu: tidak ada satu IP
wildcard; tiap query — termasuk nama yang sama di waktu berbeda
(`tidak-ada-xyz123.lab.local` → `.67` di ronde 2 maupun ronde 3) —
dijawab dengan IP sintetis dari rentang benchmarking 198.18.0.0/15
(RFC 2544). Ini perilaku **stub resolver sandbox**, bukan DNS nyata.
Implikasinya penting dan umum: **prosedur validasi harus menguji
*perilaku resolvernya*, bukan hanya satu IP**. Urutan gate yang benar:
(1) query ≥2 nama acak yang mustahil ada — bila **satu pun** resolve,
resolver tidak bisa dipercaya; (2) bila nama acak TIDAK resolve tapi
banyak hit mengarah ke satu IP, curigai wildcard klasik dan bandingkan
dengan IP kontrol; (3) baru setelah kedua gate lolos, hasil brute-force
boleh dibaca. Melewatkan gate (1) adalah kesalahan yang dilakukan hunter
pemula — dan persis kesalahan yang dicegah kuis ronde ini (§6).

### 2.2 Pra-registrasi hipotesis (metode ilmiah mini untuk recon)

Praktik ini dipinjam dari riset: tulis prediksi **sebelum** melihat data,
supaya hasil yang mengejutkan tidak "dijelaskan" sesudahnya agar cocok.
Dalam recon, hipotesis yang bagus berbunyi: "crt.sh akan menemukan X
karena …; wordlist akan melewatkan Y karena …; kontrol wildcard akan
menunjukkan Z karena …". Di lab ini keempat prediksi cocok 100% — yang
justru membuktikan model mental ronde 1–2 sudah benar, dan memberi
kepercayaan diri untuk mengulangi prosedur ini di domain nyata (di mana
prediksi yang meleset — mis. nama yang ternyata ada di crt.sh padahal
diprediksi tidak — adalah temuan yang paling berharga).

### 2.3 Daftar sumber (tambahan ronde 3; sumber ronde 1–2 tetap berlaku)

| # | Sumber | Dipakai untuk |
|---|---|---|
| 1 | crt.sh — re-query ke-3 `%.example.com` 22 Nov ~10:51 WIB (HTTP 200, 28.454 byte, 85 entri, md5 = ronde 1) | §3.2 — variabilitas crt.sh ternyata transien |
| 2 | RFC 1034 §4.3.2 (wildcard DNS) + HackTricks "53 - DNS" | §2.1 — wildcard klasik vs stub; prosedur saring |
| 3 | Ronde 1 §2 (RFC 9162, crt.sh) + Ronde 2 §2 (takeover, sertifikat kedaluwarsa) | Dasar CT log, triangulasi, CNAME dangling |

---

## 3. LAB — Perbandingan 3 metode + deteksi wildcard atas `lab.local`

Target: **satu domain lab, `lab.local`** (domain lab milik sendiri, 8
subdomain dummy yang sama seperti ronde 2). Total waktu latihan: ±30 menit
sesuai brief Space. Semua angka di bawah ini adalah hasil run nyata
(`lab-02/ronde3_mahir.py`, output lengkap di
`lab-02/hasil-ronde-3-mahir.txt`).

### 3.1 Langkah 1 — Hipotesis (5 menit, SEBELUM run apa pun)

| Sumber | Hipotesis: akan menemukan | Alasan prediksi |
|---|---|---|
| crt.sh (simulasi lab.local) | `www, api, cdn-dangling, staging-old, legacy-x7q9` (5) | Hanya nama yang pernah disertifikasi; `dev/blog/internal-db` tidak pernah punya sertifikat |
| DNS (zona lokal) | `www, api, dev, blog, internal-db` (A) + `cdn-dangling` (CNAME) = 6 | Zona adalah kebenaran DNS lab; `staging-old`/`legacy-x7q9` sengaja tanpa record |
| Wordlist (16 kata) | `www, api, dev, blog` (4) | Hanya kata tunggal umum; kata majemuk ber-hyphen + pola acak tidak ada di daftar |
| NXDOMAIN | `staging-old, legacy-x7q9` | Hanya jejak sertifikat lama |
| Kontrol wildcard | `xjksdhf92ks-lab.local` NXDOMAIN di zona, TAPI resolve di resolver sistem | Stub sandbox terbukti menjawab semua nama (ronde 1–2) |

**Hasil: keempat prediksi COCOK 100%** (dikonfirmasi script di akhir run,
§3.4). Tidak ada prediksi yang meleset.

### 3.2 Langkah 2 — Enumerasi pasif crt.sh + verifikasi DNS lokal (10 menit)

**crt.sh `example.com` — re-query ke-3:**

```bash
curl -sL --max-time 60 -A "Mozilla/5.0 Brio-Study-Lab/1.0" \
  "https://crt.sh/?q=%25.example.com&output=json" -o crtsh_example_com_requery3_2026-11-22.json
# Hasil: HTTP 200, 28.454 byte, 22 Nov 2026 ~10:51 WIB, 85 entri
# md5 575f77345949da34772f0586c3c1d181 — IDENTIK dengan ronde 1
```

| Query | Entri | Keterangan |
|---|---|---|
| Ronde 1 | 85 | Baseline |
| Ronde 2 re-query (~10:28 WIB) | 81 | `emudhra-lab` (3 sertifikat) + 1 entri Sectigo hilang |
| **Ronde 3 re-query (~10:51 WIB)** | **85** | **Identik byte-per-byte dengan ronde 1 — `emudhra-lab` KEMBALI** |

Parsing tetap sama: 85 baris → 12 nama mentah → 7 hostname → **6 subdomain**
(`www, dev, m, products, support, emudhra-lab`) + apex. Status hidup/mati
nama-nama `example.com` tetap **tidak bisa diputuskan dari VM ini**
(resolver stub — lihat §3.3).

**Verifikasi tiap subdomain `lab.local` di zona lokal** (bukan resolver
sistem — `zone-lab.local.txt` adalah kebenaran DNS lab):

| Subdomain | Tipe di zona | Status |
|---|---|---|
| `www.lab.local` | A 127.0.0.1 | Aktif |
| `api.lab.local` | A 127.0.0.1 | Aktif |
| `dev.lab.local` | A 127.0.0.1 | Aktif |
| `blog.lab.local` | A 127.0.0.1 | Aktif |
| `internal-db.lab.local` | A 127.0.0.1 | Aktif |
| `cdn-dangling.lab.local` | CNAME `brio-lab-deleted-9f3a2.github.io.` | Dangling (simulasi) |
| `staging-old.lab.local` | — (tanpa record) | **NXDOMAIN** |
| `legacy-x7q9.lab.local` | — (tanpa record) | **NXDOMAIN** |

crt.sh (simulasi, 7 baris) menemukan 5 subdomain: `www, api,
cdn-dangling, staging-old, legacy-x7q9` — **cocok hipotesis**. Dua nama
terakhir adalah jejak historis: ada di sertifikat (kedaluwarsa 2018 dan
2019), tidak ada di DNS kini.

### 3.3 Langkah 3 — Brute-force wordlist + uji wildcard (10 menit)

Wordlist ronde 1 (`wordlist-mini.txt`, 16 kata), script ronde 1
(`subdomain_enum.py`) — dijalankan terhadap `lab.local` **SAJA**.

**Uji wildcard DULU (sebelum menyimpulkan apa pun)** — 3 nama acak yang
hampir mustahil ada, lewat dua jalur:

| Nama acak | Zona lokal | Resolver sistem |
|---|---|---|
| `xjksdhf92ks-lab.local` (dari brief) | NXDOMAIN | `198.18.93.83` |
| `qqqqwwww9999-lab.local` | NXDOMAIN | `198.18.93.84` |
| `tidak-ada-xyz123.lab.local` | NXDOMAIN | `198.18.93.67` |

(`dig +short` mengonfirmasi hal yang sama: `xjksdhf92ks-lab.local` →
`198.18.93.83`, `staging-old.lab.local` → `198.18.93.66`,
`legacy-x7q9.lab.local` → `198.18.93.85` — padahal ketiganya NXDOMAIN di
zona. Bukti di `lab-02/hasil-kontrol-wildcard-ronde3.txt`.)

**Dua temuan kunci dari uji ini:**

1. **Nama acak ikut resolve → resolver tidak bisa dipercaya.** Maka
   seluruh run wordlist via resolver sistem (**16/16 "resolve"**,
   `198.18.93.65–.82`) **DIBUANG** — 12 di antaranya bukan nama di zona
   mana pun (`mail, staging, test, shop, support, admin, ftp, m,
   products, ns1, ns2, vpn`). File run-nya tetap disimpan sebagai bukti
   kontrol (`hasil-wordlist-lab-local-ronde3-sistem-resolver.txt`), bukan
   sebagai temuan.
2. **Saring-berdasarkan-IP-sama saja TIDAK cukup di sini.** IP wildcard
   yang teramati (`.67, .83, .84`) **berbeda-beda** tiap query, dan tidak
   satu pun dari 16 hit sistem memakai IP-IP itu. Hunter yang hanya
   menyaring "hasil yang IP-nya = IP wildcard" akan **meloloskan 12 false
   positive**. Aturan yang benar berlapis: (a) nama acak resolve ⇒ buang
   seluruh run; (b) nama acak tidak resolve TAPI banyak hit ke satu IP ⇒
   saring hit ber-IP wildcard itu (wildcard klasik). Di lingkungan ini
   aturan (a) yang menyelamatkan; di domain wildcard sungguhan, aturan
   (b) yang bekerja. **Keduanya harus dilakukan, berurutan.**

**Wordlist yang VALID (hanya terhadap zona lokal): 4 resolve** —
`www, api, dev, blog` — **cocok hipotesis, 0 false positive**. Yang
terlewat tetap 4/8 (50%): `internal-db` (kata majemuk), `cdn-dangling`
(kata majemuk ber-hyphen), `staging-old` (varian sufiks — `staging` ada
di wordlist, `staging-old` tidak), `legacy-x7q9` (pola acak).

### 3.4 Langkah 4 — Gabungan 3 sumber, dedup, 3 prioritas (5 menit)

**Tabel perbandingan (universe 8 subdomain `lab.local`):**

| Subdomain | crt.sh | DNS | Wordlist | Sumber | Skor |
|---|---|---|---|---|---|
| `www.lab.local` | YA | YA (A) | YA | 3/3 | 2 |
| `api.lab.local` | YA | YA (A) | YA | 3/3 | 2 |
| `dev.lab.local` | — | YA (A) | YA | 2/3 | 1 |
| `blog.lab.local` | — | YA (A) | YA | 2/3 | 1 |
| `internal-db.lab.local` | — | YA (A) | — | 1/3 | 2 |
| `cdn-dangling.lab.local` | YA | YA (CNAME) | — | 2/3 | 3 |
| `staging-old.lab.local` | YA | — (NXDOMAIN) | — | 1/3 | 3 |
| `legacy-x7q9.lab.local` | YA | — (NXDOMAIN) | — | 1/3 | 3 |

Skor: CNAME dangling +3 · sertifikat kedaluwarsa + NXDOMAIN +2 · hanya
jejak historis +1 · A aktif +1 · nama membocorkan peran +1 · 3/3 +1.
(Rincian di `ronde3_mahir.py`; skor dibuat agar peringkat bisa
direproduksi, bukan intuisi.)

**3 prioritas paling menarik (risiko, dengan tie-break yang dinyatakan):**

1. **`cdn-dangling.lab.local`** (skor 3) — CNAME ke layanan pihak ketiga
   yang sudah dihapus (`brio-lab-deleted-9f3a2.github.io`) + sertifikat
   kedaluwarsa 2025-06-01. Satu-satunya sinyal takeover yang bisa
   ditindaklanjuti; didahulukan atas dua skor-3 lainnya karena alasan ini.
2. **`staging-old.lab.local`** (skor 3) — hanya ada di crt.sh (sertifikat
   2016–2018, kedaluwarsa), kini NXDOMAIN, tidak ada di wordlist.
   Didahulukan atas `legacy-x7q9` karena nama "staging" menandai layanan
   yang mungkin dihidupkan lagi; butuh verifikasi pasif (riwayat
   sertifikat, CNAME lama, jejak arsip) sebelum apa pun.
3. **`legacy-x7q9.lab.local`** (skor 3) — hanya ada di crt.sh (sertifikat
   2018–2019, kedaluwarsa), kini NXDOMAIN, pola acak. Bukti paling jelas
   bahwa wordlist saja buta; verifikasi pasif yang sama seperti #2.
4. Peringkat 4 (dicatat, tidak masuk 3 besar — daftar live-host):
   `api.lab.local` dan `dev.lab.local` (aktif, 3/3 dan 2/3) — inilah yang
   dimaksud brief dengan "dev/staging/api": bila yang dicari adalah
   permukaan aktif untuk pengujian in-scope, `api` + `dev` adalah
   kandidatnya, sementara `staging-old` adalah kandidat historisnya.
   `internal-db.lab.local` tetap dicatat sebagai paparan (A aktif, nama
   membocorkan peran "db", tidak ada di crt.sh maupun wordlist).

**Cek CNAME takeover — pasif saja, dari zona (tanpa resolve, tanpa klaim):**
hanya `cdn-dangling.lab.local` yang punya CNAME, dan targetnya DINYATAKAN
sudah dihapus (simulasi — tidak pernah di-resolve ke internet, tidak pernah
dicoba diklaim). 7 nama lain tidak punya CNAME → tidak ada indikasi
takeover dari sisi ini. **Cukup dicatat, jangan dieksploitasi:** mencoba
mengklaim layanan adalah pengujian aktif dan hanya boleh dilakukan di
dalam scope program resmi.

**Union (dedup): 8/8 (100%)** — hanya gabungan ketiganya yang menutup
semua subdomain lab. Tidak ada satu sumber pun yang cukup sendirian.

---

## 4. Batasan, substitusi & aturan scope

- **Substitusi yang dinyatakan dengan jujur (4, sama seperti ronde 1–2
  ditambah satu):** (a) `/etc/hosts` read-only di VM → isi yang dimaksud
  disimpan di `hosts-lab.local` dan dibaca resolver lab; (b) `lab.local`
  bukan domain publik → data crt.sh-nya simulasi bermodel pola nyata
  `example.com` ronde 1; (c) `subfinder`/`amass`/`gobuster` tidak
  diinstal → script stdlib (`ronde3_mahir.py`, lanjutan
  `subdomain_enum.py` ronde 1); (d) **BARU ronde 3:** tidak ada resolver
  DNS normal di VM ini (stub menjawab semua nama) → zona file lokal
  adalah satu-satunya kebenaran DNS, dan semua hasil resolver sistem
  diperlakukan sebagai *objek uji*, bukan sumber data.
- **Yang TIDAK dilakukan:** tidak ada request HTTP ke server mana pun;
  tidak ada query DNS ke resolver luar untuk `lab.local`; tidak ada
  resolve terhadap target CNAME simulasi (`brio-lab-deleted-9f3a2.github.io`
  tidak pernah dicek ke internet — status "mati" adalah asumsi simulasi);
  tidak ada port scan, AXFR, brute-force login, klaim layanan, atau
  pengujian terhadap sistem nyata mana pun.
- **Aturan scope Space (keras):** perbandingan 3 metode ini hanya
  dipraktikkan di luar lab pribadi pada aset yang secara eksplisit
  in-scope pada program bounty yang mengizinkan (jawaban kuis ronde 1,
  opsi 1). Nama yang hanya ditemukan satu sumber tidak boleh langsung
  diuji aktif — verifikasi pasif dulu, dan pengujian aktif tetap menunggu
  scope tertulis.

---

## 5. Jurnal (10 baris)

1. Perbandingan 3 sumber atas 8 subdomain `lab.local`: crt.sh menemukan 5 (2 unik: `staging-old`, `legacy-x7q9`), DNS zona menemukan 6 (1 unik: `internal-db`), wordlist menemukan 4 (0 unik — subset DNS); union ketiganya 8/8, tidak ada satu sumber yang menutup semuanya.
2. False positive: crt.sh 0 sebagai arsip (2 bila salah dibaca sebagai "masih hidup"); DNS zona 0; wordlist-vs-zona 0; wordlist-vs-resolver-sistem 12/16 (75%) — dan seluruh run sistem itu dibuang, bukan disaring per IP.
3. Wordlist melewatkan 4/8 (50%) karena kata majemuk ber-hyphen (`internal-db`, `cdn-dangling`, `staging-old`) dan pola acak (`legacy-x7q9`) — alasan yang sama seperti ronde 2, kini diprediksi dulu lewat hipotesis dan terbukti cocok 100%.
4. Cara mendeteksi wildcard: query ≥2 nama acak yang mustahil ada (`xjksdhf92ks-lab.local` → `198.18.93.83`, `qqqqwwww9999-lab.local` → `.84`) SEBELUM membaca hasil brute-force; bila satu pun resolve, resolver tidak bisa dipercaya.
5. Cara menangani wildcard: dua lapis — (a) nama acak resolve ⇒ buang seluruh run resolver itu; (b) nama acak tidak resolve tapi banyak hit ke satu IP ⇒ saring hit ber-IP wildcard itu; di VM ini hanya (a) yang menyelamatkan, karena stub memberi IP baru tiap query sehingga saring-IP saja meloloskan 12 false positive.
6. crt.sh sendiri tidak stabil antar-query, tapi anomali ronde 2 (81 entri) ternyata transien: re-query ke-3 kembali 85 entri dengan md5 identik ronde 1 — simpan file mentah + md5 + waktu tiap query, jangan laporkan angka crt.sh tanpa konteks waktu.
7. Prioritas 1 `cdn-dangling.lab.local` (CNAME dangling + sertifikat kedaluwarsa = pola takeover), prioritas 2 `staging-old.lab.local` (staging terlupakan 2016–2018), prioritas 3 `legacy-x7q9.lab.local` (pola acak, bukti buta-wordlist); ketiganya skor 3, urutan diputuskan tie-break yang dinyatakan di §3.4.
8. Satu-satunya indikasi takeover adalah CNAME `cdn-dangling` → `brio-lab-deleted-9f3a2.github.io` (dinyatakan mati, simulasi); 7 nama lain tidak punya CNAME — indikasi ini cukup dicatat, tidak boleh dicoba diklaim di luar scope program resmi.
9. Langkah berikutnya yang aman dan in-scope bila ini program nyata: (a) verifikasi pasif kandidat historis (riwayat sertifikat lengkap, CNAME/DNS lama via arsip, jejak Wayback) — tanpa satu paket pun ke target; (b) konfirmasi scope tertulis atas `api`/`dev` (live-host) sebelum pengujian aktif apa pun; (c) ulangi validasi DNS dari resolver normal (`dig @8.8.8.8`) di luar sandbox sebelum mengklaim status hidup/mati nama nyata mana pun.
10. Pelajaran Mahir ronde ini: recon yang baik dimulai SEBELUM tool dijalankan (hipotesis pra-registrasi), divalidasi dengan kontrol negatif (nama acak), dan diakhiri dengan peringkat yang bisa direproduksi orang lain (skor eksplisit) — tool-nya sederhana, disiplinnyalah yang membedakan.

---

## 6. Kuis Space

**Pertanyaan:** crt.sh menemukan `staging.target.lab` tapi `dig` tidak
menemukan record A; brute-force wordlist menemukan ratusan subdomain
semuanya ke IP yang sama. Interpretasi + langkah paling tepat?

- 0 = `staging` sudah tidak aktif, tapi ratusan hasil wordlist itu temuan valid — lanjut probing semuanya
- **1 = `staging` kemungkinan sudah tidak aktif, dan ratusan hasil wordlist kemungkinan wildcard DNS — verifikasi dengan subdomain acak yang tidak mungkin ada, lalu saring hasil yang mengarah ke IP wildcard sebelum melanjutkan** ✅
- 2 = Laporkan `staging` sebagai temuan takeover dan ratusan subdomain itu sebagai temuan enumerasi
- 3 = Buang semua hasil — crt.sh dan wordlist sama-sama tidak bisa dipercaya

**Jawaban benar: opsi 1.**

Alasan: (a) Opsi 0 salah — "ratusan hasil ke IP yang sama" adalah ciri
khas wildcard, bukan bukti ratusan layanan; probing semuanya berarti
menguji satu wildcard berulang-ulang dan melaporkan false positive massal.
(b) Opsi 2 salah — sertifikat tanpa record A bukan bukti takeover
(takeover butuh CNAME dangling ke layanan yang bisa diklaim), dan daftar
subdomain saja bukan temuan bounty. (c) Opsi 3 salah — membuang semuanya
sama kelirunya dengan mempercayai semuanya: crt.sh tetap memberi jejak
historis yang benar (`staging` pernah ada), dan wordlist tetap berguna
setelah hasil wildcard-nya disaring. (d) Opsi 1 benar karena memisahkan
dua sinyal dengan tepat: `staging` yang hanya ada di crt.sh dibaca
sebagai **kemungkinan sudah tidak aktif** (jejak historis, verifikasi
pasif lanjutan), sementara ratusan hasil wordlist dibaca sebagai
**kemungkinan wildcard** yang harus dibuktikan dulu dengan subdomain acak
— lalu hasilnya disaring berdasarkan IP wildcard sebelum satu langkah
pun dilanjutkan. Ini persis yang dilakukan lab ronde 3 (§3.3): nama acak
`xjksdhf92ks-lab.local` ikut resolve → run sistem dibuang — dengan
catatan Mahir tambahannya bahwa bila IP wildcard-nya tidak tunggal
(seperti stub VM ini), saring-IP saja tidak cukup dan seluruh run harus
dibuang.

---

## 7. File lab (bukti)

```
~/workspace/brio-belajar/bounty-security/2026-11-22/
├── lesson-02-recon-ronde-3.md          ← file ini
└── lab-02/
    ├── ronde3_mahir.py                              ← script ronde 3: hipotesis + wildcard 3 nama + skor prioritas
    ├── hasil-ronde-3-mahir.txt                      ← output lengkap ronde 3 (hipotesis 100% cocok, tabel, skor)
    ├── crtsh_example_com_requery3_2026-11-22.json   ← re-query crt.sh ke-3: HTTP 200, 85 entri, md5 = ronde 1
    ├── hasil-kontrol-wildcard-ronde3.txt            ← dig kontrol: xjksdhf92ks/.83, staging-old/.66, legacy/.85 (semua palsu)
    ├── hasil-wordlist-lab-local-ronde3-sistem-resolver.txt ← run sistem 16/16 — DIBUANG (bukti kontrol)
    └── (ronde 1–2, tetap berlaku) subdomain_enum.py, triangulasi_lab_local.py,
        wordlist-mini.txt, zone-lab.local.txt, hosts-lab.local,
        crtsh_example_com.json (85), crtsh_example_com_requery_2026-11-22.json (81),
        crtsh_lab_local_simulated.json, hasil-triangulasi-lab-local.txt
```

**Ringkasan angka (yang jujur):**
- crt.sh `%.example.com` re-query ke-3 22 Nov ~10:51 WIB: **HTTP 200, 85
  entri, 28.454 byte, md5 identik ronde 1** — anomali ronde 2 (81 entri)
  terbukti transien; parsing tetap 85 → 12 nama mentah → 6 subdomain.
- Triangulasi `lab.local` (8 subdomain): **crt.sh 5 · DNS 6 · wordlist 4 ·
  union 8/8 · hanya crt.sh 2 · hanya DNS 1 · wordlist unik 0 · wordlist
  melewatkan 4/8 (50%)** — hipotesis pra-registrasi cocok 100%.
- Uji wildcard: **3/3 nama acak resolve di resolver sistem** (`.67/.83/.84`,
  IP berbeda-beda) padahal NXDOMAIN di zona → run sistem 16/16 DIBUANG;
  saring-IP-sama saja akan meloloskan 12 false positive.
- DNS sistem atas `lab.local`: **16/16 "resolve" — DINYATAKAN TIDAK VALID**
  (stub sandbox; bukti kontrol di file hasil-kontrol-wildcard-ronde3.txt).
- Tindak lanjut: ulangi validasi DNS dari resolver publik normal
  (`dig @8.8.8.8`) di luar sandbox sebelum mengklaim status hidup/mati
  nama nyata mana pun; di lab lokal, zona file adalah kebenaran DNS-nya.
