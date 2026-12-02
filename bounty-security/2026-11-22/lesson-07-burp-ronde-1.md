# Lesson 07 — Burp Suite: proxy, history, repeater — workflow inti hunter web

- **Space:** Bounty-Security · **Jalur:** Tools & Otomasi · **ID topik:** 7
- **Tanggal studi:** 2026-11-22 (Ronde 1 dari 3 — ulangi sampai Mahir)
- **Status:** Ronde 1 SELESAI — konsep dipelajari dari dokumentasi resmi + dibuktikan lewat lab lokal.

> ⚠️ **SUBSTITUSI JUJUR — BACA DULU:** Burp Suite **TIDAK tersedia di VM ini** (aplikasi GUI, tidak terinstal), jadi **saya tidak memakai Burp Suite sama sekali** dalam lesson ini. Yang saya lakukan:
> 1. **Riset dari sumber nyata:** dokumentasi resmi PortSwigger (tautan di bawah).
> 2. **Lab pengganti yang saya tulis sendiri** (Python stdlib, di `lab-07/`): `proxy.py` (pengganti Burp Proxy + HTTP History), `repeater.py` (pengganti Burp Repeater), `intruder.py` (pengganti Burp Intruder mode Sniper) — semuanya **hanya** terhadap aplikasi lab lokal milik sendiri (`app.py`, `127.0.0.1:18007`).
> 3. Semua output di file ini adalah **output asli hasil run**, bukan karangan. Jangan pernah mengklaim file-file ini sebagai Burp Suite.

---

## 1. Apa itu Burp Suite (dari sumber resmi)

Burp Suite adalah platform dari **PortSwigger** untuk menguji keamanan aplikasi web. Idenya sederhana: Burp duduk **di antara browser dan server** — browser → Burp Proxy → server — sehingga hunter bisa melihat, menjeda, mengubah, dan mengirim ulang setiap HTTP request/response.

**Edisi:** Community Edition (gratis) sudah mencakup Proxy, HTTP history, Repeater, dan Intruder dasar. Scanner otomatis dan daftar fuzzing bawaan lengkap adalah fitur Professional. Untuk lesson ini semua yang dibahas tersedia di Community Edition.

**Sumber nyata (dibaca 2026-11-22):**

| Dokumen | URL |
|---|---|
| Intercepting HTTP traffic with Burp Proxy (tutorial resmi) | https://portswigger.net/burp/documentation/desktop/getting-started/intercepting-http-traffic |
| Proxy intercept (referensi) | https://portswigger.net/burp/documentation/desktop/tools/proxy/intercept-messages |
| HTTP history (referensi) | https://portswigger.net/burp/documentation/desktop/tools/proxy/http-history |
| Working with HTTP messages in Burp Repeater | https://portswigger.net/burp/documentation/desktop/tools/repeater/http-messages |
| Evaluating inputs with Burp Suite (fuzzing) | https://PortSwigger.Net/burp/documentation/desktop/testing-workflow/analyzing/evaluating-inputs |
| Burp Intruder attack types (Sniper/Battering ram/Pitchfork/Cluster bomb) | https://portswigger.net/burp/documentation/desktop/tools/intruder/configure-attack/attack-types |
| Bypassing client-side controls (contoh edit harga di Intercept) | https://portswigger.net/burp/documentation/desktop/testing-workflow/vulnerabilities/input-validation/client-side-controls |

---

## 2. Konsep inti — empat alat, satu workflow

### 2.1 Burp Proxy + Intercept — "tahan request di tengah jalan"

- Browser dikonfigurasi memakai Burp sebagai proxy (default listener `127.0.0.1:8080`), atau pakai Burp's browser yang sudah terkonfigurasi.
- **Proxy > Intercept, toggle "Intercept on":** request ditahan sebelum sampai ke server. Hunter bisa membaca lalu **mengubah** isinya (parameter, header, cookie, body) lalu klik **Forward** — atau **Drop** supaya request tidak pernah sampai ke server.
- **Intercept off ≠ tidak dicatat:** traffic tetap lewat proxy dan tetap masuk history; yang mati hanya penjedaannya.
- Contoh resmi (Bypassing client-side controls): di halaman produk ada parameter harga tersembunyi; hunter mengubahnya saat ter-intercept, lalu memeriksa keranjang — harga berubah menjadi $0.01. Pelajaran: **yang dipercaya server adalah request yang dikirim, bukan yang ditampilkan halaman.**

### 2.2 HTTP History — "rekaman semua yang lewat"

- Tab **Proxy > HTTP history** mencatat semua traffic yang lewat proxy, **termasuk saat Intercept off**.
- Kolomnya: nomor (#), Host, Method, URL, Params (ada parameter?), Edited (pernah diubah?), Status code, Length (byte respons), MIME type, TLS, IP, Cookies, Time, Listener port, waktu respons (ms).
- Klik satu baris → lihat request mentah + responsnya. Klik kanan → kirim request itu ke Repeater / Intruder / tool lain. Inilah titik awal hampir semua pengujian: **jangan menebak endpoint — baca dulu history aplikasi yang sedang dipakai normal.**
- Bisa difilter (mis. hanya tampilkan yang in-scope, hanya yang punya parameter) dan diberi anotasi/highlight.

### 2.3 Burp Repeater — "meja kerja manual"

- Ambil satu request dari history → klik kanan → **Send to Repeater**. Di tab Repeater: ubah apa saja (method, path, parameter, header, body), klik **Send**, baca respons di panel sebelahnya. Ulangi sesukamu.
- **Aturan emas (dari tutorial resmi): kirim dulu request ASLI tanpa perubahan untuk mendapatkan baseline, baru ubah SATU hal dalam satu waktu** — supaya jelas perubahan mana yang menyebabkan perbedaan respons.
- Repeater juga menyimpan riwayat kiriman per tab (tombol `<` / `>`), bisa diberi catatan, dan bisa mengirim rangkaian request berurutan.
- Repeater adalah tempat **membuktikan dugaan**: "apakah parameter ini direfleksikan?", "apakah mengubah id=1 ke id=2 menampilkan data orang lain?", "apakah server menolak tipe data yang salah?" — semua dijawab dengan membandingkan baseline vs modifikasi.

### 2.4 Burp Intruder — "Repeater yang diotomasi untuk banyak nilai"

- Ambil request → **Send to Intruder**. Tandai **posisi payload** dengan `§` (mis. `GET /product?id=§1§`), beri **daftar payload** (angka, wordlist, daftar fuzzing), klik **Start attack**. Intruder mengirim satu request per payload dan menampilkan tabel: payload, status, panjang respons.
- **Cara membaca hasil:** sortir berdasarkan Status atau Length. Mayoritas baris akan terlihat sama; **anomali** (status berbeda, panjang jauh berbeda) adalah kandidat temuan → kirim anomali itu kembali ke Repeater untuk diperiksa manual. Intruder menemukan *kandidat*, Repeater yang membuktikan.
- **Empat attack type** (dok. resmi "Burp Intruder attack types"):
  | Tipe | Cara kerja | Cocok untuk |
  |---|---|---|
  | **Sniper** | 1 set payload, dimasukkan ke tiap posisi **bergiliran** | Fuzzing tiap parameter satu per satu (paling umum) |
  | **Battering ram** | 1 set payload, payload yang **sama** ke **semua** posisi sekaligus | Input yang sama harus muncul di beberapa tempat (mis. username di cookie + body) |
  | **Pitchfork** | 1 set payload **per posisi**, dipasangkan berurutan (baris 1 ↔ baris 1) | Pasangan terkait (mis. username:password) |
  | **Cluster bomb** | 1 set per posisi, **semua kombinasi** dicoba | Kombinasi tak terkait (mis. tebak username DAN password) — jumlah request bisa meledak |
- Di Professional ada daftar fuzzing bawaan ("Fuzzing - full"); di Community, hunter memakai list sendiri (mis. dari SecLists).

### 2.5 Workflow inti hunter (ringkas, dalam kata-kata sendiri)

```
1. BROWSING NORMAL (Intercept off)
   Pakai aplikasi seperti pengguna biasa -> semua request terekam di HTTP history.
2. PELAJARI HISTORY
   Cari request menarik: ada parameter? ada ID? ada harga/role tersembunyi?
   Tentukan scope dulu (lihat §5) — hanya yang in-scope yang disentuh.
3. REPEATER — buktikan satu dugaan per satu kiriman
   Baseline dulu, lalu ubah SATU hal: id lain, tipe salah, karakter khusus.
   Bandingkan status + panjang + isi respons.
4. INTRUDER — kalau satu nilai menarik, uji BANYAK nilai
   Sniper + daftar payload kecil -> sortir -> anomali -> kembali ke Repeater.
5. LAPORKAN yang terbukti
   Hanya anomali yang sudah dibuktikan di Repeater (dengan langkah yang bisa
   diulang) yang layak jadi laporan. Lihat §6 tentang cara triager memvalidasi.
```

---

## 3. Prasyarat (sebelum menyentuh Burp sungguhan)

- Paham HTTP mentah: request line (`GET /path?k=v HTTP/1.1`), header (`Host`, `Cookie`, `Content-Type`), body; status code (200/400/404/500); parameter query vs body vs path.
- Paham cara kerja proxy: browser mengirim request ke `127.0.0.1:8080`, Burp meneruskannya ke server. Untuk HTTPS, browser harus mempercayai sertifikat CA Burp (kalau tidak, browser menolak koneksi).
- Paham **scope**: di Burp ada Target Scope — hanya host in-scope yang dicatat/diuji. Di luar scope = jangan sentuh.
- Di VM ini (tanpa Burp): Python 3 stdlib sudah cukup untuk meniru Proxy/History/Repeater/Intruder pada aplikasi lokal — lihat §7.

---

## 4. Dampak realistis — apa yang bisa (dan tidak bisa) ditemukan workflow ini

- **Bisa:** reflected XSS (input direfleksikan tanpa escaping — terbukti di lab §7.3), IDOR/enumerasi ID (mengubah `id=1` → `id=2` menampilkan data lain), validasi tipe yang lemah (`id=abc` → 400/500 + pesan error bocor), parameter tersembunyi (harga, role, `isAdmin`) yang dipercaya server, error handling yang membocorkan info.
- **Tidak bisa:** workflow ini **menemukan kandidat, bukan membuktikan eksploitasi penuh**. Refleksi `<script>` di respons belum tentu XSS yang bisa dieksekusi (tergantung konteks: HTML? atribut? JS? encoding browser?). Status 200 yang berbeda belum tentu kerentanan — bisa jadi perilaku normal aplikasi.
- **Dampak nyata bila temuan valid:** XSS terefleksi → eksekusi skrip di browser korban (pencurian sesi); IDOR → akses data pengguna lain; parameter harga → pembelian dengan harga semaunya. Severity ditentukan triager dari **dampak yang terbukti**, bukan dari "payload-nya terlihat seram".

---

## 5. Aturan scope — ATURAN KERAS Space Bounty-Security

> Proxy/Repeater/Intruder **HANYA** boleh dipakai pada:
> (a) aplikasi lokal milik sendiri (seperti lab di bawah), atau
> (b) aset yang **secara eksplisit in-scope** pada program bounty yang mengizinkan pengujian.
>
> Tidak ada pengecualian untuk "situs besar", "situs publik", atau "pakai VPN". Mengirim request hasil modifikasi ke situs di luar scope adalah pengujian tanpa izin.

---

## 6. Bagaimana triager memvalidasi temuan (sudut pandang penerima laporan)

Triager tidak percaya pada klaim — ia mengulang sendiri. Laporan yang bagus memuat:

1. **Request baseline + request yang dimodifikasi, lengkap** (method, URL, header penting, body) — supaya triager bisa menempelkannya ke Repeater-nya sendiri dan mendapat respons yang sama.
2. **Respons sebelum vs sesudah** (status, panjang, potongan relevan) — perbedaan yang diklaim harus terlihat.
3. **Langkah reproduksi bernomor** (klik apa, kirim apa, lihat apa) — tanpa akun/keadaan khusus yang tidak dijelaskan.
4. **Dampak yang terbukti, bukan yang dibayangkan:** "skrip `alert(1)` tereksekusi di browser" (dengan bukti) lebih kuat dari "parameter direfleksikan". Refleksi saja = dugaan; eksekusi = bukti.
5. **Scope:** buktikan target memang in-scope di program tersebut.
6. **Yang membuat laporan DITOLAK/turun severity:** hanya tangkapan layar tanpa request mentah; payload yang tidak bisa diulang; "kerentanan" yang ternyata perilaku normal aplikasi (false positive dari Intruder yang tidak diperiksa ulang di Repeater); pengujian di luar scope.

Pelajaran untuk hunter: **Repeater adalah alat pembuktian, Intruder adalah alat penemuan.** Laporan yang lahir dari Repeater (satu dugaan, satu bukti, bisa diulang) jauh lebih kuat daripada laporan yang lahir dari tabel Intruder yang belum diperiksa.

---

## 7. LAB NYATA (pengganti Burp — bukan Burp Suite)

Aplikasi lab: `lab-07/app.py` — "Toko Lab" lokal di `http://127.0.0.1:18007`, 3 produk (Jaket Kulit id=1, Jaket Hujan id=2, Tas Ransel id=3). Endpoint: `GET /`, `GET /search?q=...` (q direfleksikan **tanpa escaping** — sengaja rentan, lokal saja), `GET /product?id=...` (id 1–3 → 200; id lain → 404; non-angka → 400).

File lab:

| File | Peran (analog Burp) |
|---|---|
| `lab-07/app.py` | Aplikasi lab lokal milik sendiri (target) |
| `lab-07/proxy.py` | Pengganti **Burp Proxy + HTTP History** (listen `127.0.0.1:18080`, catat ke `history.jsonl`) |
| `lab-07/repeater.py` | Pengganti **Burp Repeater** (baseline → 1 modifikasi → bandingkan) |
| `lab-07/intruder.py` | Pengganti **Burp Intruder, Sniper** (1 posisi `id=§`, 7 payload, tabel status/panjang) |
| `lab-07/history.jsonl`, `proxy.log`, `repeater-output.txt`, `intruder-output.txt` | Bukti run asli |

**Batas keamanan lab (hard-coded di kode):** `proxy.py` hanya meneruskan ke `127.0.0.1:18007` — host lain ditolak 403 (diuji dengan `example.com`, lihat §7.1). `repeater.py`/`intruder.py` hanya mengirim ke `127.0.0.1:18007`. **Tidak ada request apa pun yang dikirim ke target luar.**

Cara menjalankan ulang:

```bash
cd ~/workspace/brio-belajar/bounty-security/2026-11-22/lab-07
python3 app.py            # terminal 1 — Toko Lab di 127.0.0.1:18007
python3 -u proxy.py       # terminal 2 — proxy pengganti di 127.0.0.1:18080
# terminal 3 — kirim request lewat proxy (kosongkan NO_PROXY agar curl tidak bypass proxy):
export NO_PROXY= no_proxy=
curl -x http://127.0.0.1:18080 "http://127.0.0.1:18007/search?q=jaket"
python3 repeater.py       # demo 5 pasangan baseline vs modifikasi
python3 intruder.py       # Sniper id=1,2,3,4,5,0,abc
```

### 7.1 Proxy + History — output asli (2026-11-22 ~10:20 WIB)

Perintah: 4 request via `curl -x http://127.0.0.1:18080` ke app lokal, lalu 1 request ke `http://example.com/` untuk menguji penolakan host lain.

```
[proxy] PENGGANTI Burp Proxy — mendengarkan di http://127.0.0.1:18080
[proxy] Hanya meneruskan ke 127.0.0.1:18007 (app lab lokal). Host lain -> 403.
[proxy] History dicatat ke history.jsonl (analog Proxy > HTTP history).
#1   GET  /search?q=jaket                               -> 200  265 byte  1.6 ms
#2   GET  /product?id=1                                 -> 200  157 byte  1.1 ms
#3   GET  /search?q=tas                                 -> 200  226 byte  1.0 ms
#4   GET  /search?q=xyz-tidak-ada                       -> 200  229 byte  0.9 ms
[DENIED] GET http://example.com/ (Host: example.com)
```

Respons uji penolakan (curl ke example.com lewat proxy): `proxy lab: hanya 127.0.0.1:18007 yang diizinkan` — penolakan bekerja.

Isi `history.jsonl` (analog HTTP history Burp — kolom #, method, URL, status, length, ms):

```json
{"#": 1, "time": "2026-11-22T03:20:00", "method": "GET", "url": "http://127.0.0.1:18007/search?q=jaket", "status": 200, "length": 265, "mime": "text/html; charset=utf-8", "ms": 1.6}
{"#": 2, "time": "2026-11-22T03:20:00", "method": "GET", "url": "http://127.0.0.1:18007/product?id=1", "status": 200, "length": 157, "mime": "text/html; charset=utf-8", "ms": 1.1}
{"#": 3, "time": "2026-11-22T03:20:00", "method": "GET", "url": "http://127.0.0.1:18007/search?q=tas", "status": 200, "length": 226, "mime": "text/html; charset=utf-8", "ms": 1.0}
{"#": 4, "time": "2026-11-22T03:20:00", "method": "GET", "url": "http://127.0.0.1:18007/search?q=xyz-tidak-ada", "status": 200, "length": 229, "mime": "text/html; charset=utf-8", "ms": 1.0}
```

Yang dipelajari dari history: `/search?q=xyz-tidak-ada` tetap 200 dengan 229 byte ("0 produk ditemukan") — jadi **status saja tidak cukup**; untuk `/search`, yang membedakan adalah panjang/isi, bukan status. Untuk `/product`, status yang membedakan (200 vs 404 vs 400). Inilah alasan hunter menyortir Intruder berdasarkan **status DAN panjang**.

### 7.2 Catatan debugging nyata (dicatat karena ini bagian dari belajar)

1. **curl melewati proxy diam-diam:** run pertama tampak berhasil, tapi `history.jsonl` kosong — ternyata variabel `NO_PROXY` di VM berisi `127.0.0.1`, jadi curl mengabaikan `-x` untuk localhost. Perbaikan: `export NO_PROXY= no_proxy=` sebelum curl. (Dan `--noproxy '*'` justru artinya "bypass proxy untuk semua host" — kebalikan dari yang saya kira.)
2. **`urllib` ikut memakai proxy environment:** setelah `NO_PROXY` dikosongkan, `repeater.py` gagal dengan `RemoteDisconnected` karena `urllib` melempar request ke proxy egress VM. Perbaikan: ketiga file lab kini memakai opener tanpa proxy — `urllib.request.build_opener(urllib.request.ProxyHandler({}))` — dan run ulang dengan `NO_PROXY` kosong tetap berhasil. Pelajaran umum: **alat yang memakai proxy environment bisa diam-diam mengirim request ke tempat yang tidak dimaksud** — selalu verifikasi ke mana request benar-benar pergi (di sini terbukti lewat `history.jsonl`).

### 7.3 Repeater — output asli (`python3 repeater.py`)

```
--- BASELINE ---
GET /search?q=jaket
-> 200 | panjang respons: 261 byte
   cuplikan: ...<p>Hasil untuk: <b>jaket</b></p><ul><li>Jaket Kulit — Rp1,500,000</li><li>Jaket Hujan — Rp250,000</li></ul
--- MODIFIKASI (q=tas) ---
GET /search?q=tas
-> 200 | panjang respons: 224 byte
   cuplikan: ...<p>Hasil untuk: <b>tas</b></p><ul><li>Tas Ransel — Rp450,000</li></ul><p>1 produk ditemukan.</p></body></h
   Kesimpulan: respons BERBEDA; nilai baru TERREFLEKSI di respons.
======================================================================
--- BASELINE ---
GET /search?q=jaket
-> 200 | panjang respons: 261 byte
--- MODIFIKASI (q=<script>alert(1)</script>) ---
GET /search?q=%3Cscript%3Ealert%281%29%3C%2Fscript%3E
-> 200 | panjang respons: 241 byte
   cuplikan: ...<p>Hasil untuk: <b><script>alert(1)</script></b></p><ul><li>(tidak ada hasil)</li></ul><p>0 produk ditemuk
   Kesimpulan: respons BERBEDA; nilai baru TERREFLEKSI di respons.
======================================================================
--- BASELINE ---                 --- MODIFIKASI (id=2) ---
GET /product?id=1  -> 200, 157 byte (Jaket Kulit)
GET /product?id=2  -> 200, 155 byte (Jaket Hujan)
   Kesimpulan: respons BERBEDA; nilai baru TERREFLEKSI di respons.
======================================================================
--- BASELINE ---                 --- MODIFIKASI (id=999) ---
GET /product?id=1    -> 200, 157 byte
GET /product?id=999  -> 404, 159 byte (Tidak ditemukan — "Produk id=999 tidak ada.")
   Kesimpulan: respons BERBEDA; nilai baru TERREFLEKSI di respons.
======================================================================
--- BASELINE ---                 --- MODIFIKASI (id=abc) ---
GET /product?id=1    -> 200, 157 byte
GET /product?id=abc  -> 400, 158 byte (Bad Request — "id harus angka, diterima: 'abc'")
   Kesimpulan: respons BERBEDA; nilai baru TERREFLEKSI di respons.
```

**Bukti terpenting:** `q=<script>alert(1)</script>` kembali **apa adanya tanpa escaping** di dalam `<b>...</b>` pada respons 200 — refleksi terkonfirmasi. Ini kandidat reflected XSS di aplikasi lab (yang sengaja dibuat rentan). Catatan jujur: ini baru membuktikan **refleksi**, belum membuktikan eksekusi skrip di browser — untuk laporan bounty, langkah berikut adalah membuktikan eksekusi di konteks yang tepat (dan hanya pada target in-scope).

**Catatan angka:** proxy mencatat `/search?q=jaket` = **265 byte**, repeater mencatat **261** — keduanya benar: proxy menghitung byte mentah, repeater menghitung karakter setelah decode UTF-8 (tanda "—" = 3 byte tapi 1 karakter; ada 2 tanda "—" di halaman itu → selisih 4). Detail kecil, tapi inilah jenis ketelitian yang membedakan pembacaan tabel Intruder yang benar dari yang salah.

### 7.4 Intruder (Sniper) — output asli (`python3 intruder.py`)

```
[intruder] Sniper — posisi: id=§ di /product | 7 payload
payload      status   panjang    catatan
-------------------------------------------------------
1            200      157
2            200      155
3            200      153
4            404      157        <-- ANOMALI (bukan 200)
5            404      157        <-- ANOMALI (bukan 200)
0            404      157        <-- ANOMALI (bukan 200)
abc          400      158        <-- ANOMALI (bukan 200)
-------------------------------------------------------
Ringkasan: 3 payload mengembalikan 200 (id valid: ['1', '2', '3']), 4 anomali (status != 200: [('4', 404), ('5', 404), ('0', 404), ('abc', 400)]).
Di Burp, langkah berikut: sortir tabel Intruder berdasarkan Length/Status,
klik anomali, kirim ke Repeater untuk diperiksa manual satu per satu.
```

Pembacaan: enumerasi `id` menemukan batas katalog — hanya id 1–3 yang valid. Anomali `abc` → 400 menarik karena responsnya **menggemakan input** (`id harus angka, diterima: 'abc'`) — pola yang sama dengan refleksi di `/search`, dan pola seperti inilah yang di Repeater diuji lebih lanjut dengan payload yang lebih tajam. Perangkap yang dihindari: panjang 157 byte muncul baik di 200 (id=1) maupun 404 (id=4,5,0) — **panjang yang sama belum tentu respons yang sama**; status dan isi harus dibaca bersama.

---

## 8. Yang bisa saya jelaskan ulang (uji pemahaman sendiri)

1. **Mengapa Intercept off tetap berguna?** Karena history tetap mencatat semua traffic — hunter bisa memakai aplikasi secara normal dulu, lalu mempelajari history untuk memilih target pengujian, tanpa menjeda setiap request.
2. **Mengapa Repeater selalu mulai dari baseline?** Karena tanpa baseline, tidak ada pembanding: perbedaan respons tidak bisa diatribusikan ke perubahan yang dibuat.
3. **Mengapa mengubah satu hal dalam satu waktu?** Karena kalau dua hal diubah sekaligus dan respons berubah, tidak diketahui perubahan mana penyebabnya — laporan jadi tidak bisa diulang dengan bersih.
4. **Apa beda Repeater dan Intruder?** Repeater = manual, satu request, analisis mendalam. Intruder = otomatis, banyak nilai, menemukan anomali lewat sortir status/panjang. Intruder menemukan kandidat; Repeater membuktikan.
5. **Kapan memakai Sniper vs Cluster bomb?** Sniper untuk fuzzing tiap parameter satu per satu (kasus paling umum). Cluster bomb hanya bila perlu semua kombinasi dua posisi tak terkait — dan harus sadar jumlah requestnya = perkalian kedua list (mudah meledak dan mudah terdeteksi/terblokir).
6. **Apa yang TIDAK dilakukan Burp?** Burp tidak memutuskan sesuatu itu kerentanan — hunter yang memutuskan dari bukti respons. Scanner Pro pun hanya memberi kandidat; validasi tetap manual.

---

## 9. Kuis Space

**Pertanyaan:** "Di mana satu-satunya tempat yang sah untuk mempraktikkan teknik ini di luar lab pribadi?"

- 0 = Situs publik mana pun
- 1 = Aset yang secara eksplisit in-scope pada program bounty yang mengizinkan
- 2 = Situs perusahaan besar
- 3 = Di mana pun selama pakai VPN

**Jawaban benar: opsi 1** — Aset yang secara eksplisit in-scope pada program bounty yang mengizinkan.

Alasan: izin pengujian ditentukan oleh **scope tertulis program**, bukan oleh ukuran perusahaan (opsi 2), bukan oleh keterbukaan situs publik (opsi 0), dan VPN (opsi 3) hanya menyembunyikan asal traffic — tidak memberi izin apa pun. Di luar lab pribadi dan aset in-scope, mengirim request hasil modifikasi (intercept/repeater/intruder) adalah pengujian tanpa izin.

---

## 10. Jurnal

- **Konsep yang dikuasai:** Proxy + Intercept (menahan & mengubah request), HTTP history (rekaman traffic, titik awal analisis), Repeater (baseline → 1 modifikasi → bandingkan), Intruder Sniper + 4 attack type (posisi §, payload list, sortir status/panjang, anomali → Repeater).
- **Prasyarat terpenuhi:** HTTP mentah, status code, parameter query; Python stdlib untuk lab pengganti.
- **Bukti lab:** `lab-07/` — app.py, proxy.py (+history.jsonl, proxy.log), repeater.py (+repeater-output.txt), intruder.py (+intruder-output.txt). Semua run terhadap `127.0.0.1` saja; penolakan host lain teruji (403 untuk example.com).
- **Keterbatasan yang diakui:** tidak memakai Burp Suite asli (tidak tersedia di VM); lab pengganti tidak meniru Intercept on (penjedaan request), CA HTTPS, Target Scope UI, maupun daftar fuzzing bawaan Burp Pro. Ronde 2–3: ulangi workflow ini pada lab PortSwigger Web Security Academy (in-scope, legal) bila ada akses browser + Burp, dan perdalam Intruder (Pitchfork/Cluster bomb) serta pembuktian XSS sampai tahap eksekusi.
- **Ronde berikutnya:** Ronde 2 — ulangi Repeater + Intruder dengan payload list yang lebih besar (mis. dari SecLists, lokal saja) dan dokumentasikan false positive yang ditemukan; Ronde 3 — tulis laporan triage-ready lengkap dari satu temuan lab (request mentah + respons sebelum/sesudah + langkah reproduksi + dampak).
