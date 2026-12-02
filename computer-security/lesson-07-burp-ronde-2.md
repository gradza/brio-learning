# Lesson 07 — Burp Suite: History → Repeater untuk IDOR (Parameter Tampering)

- **Space:** Bounty-Security · **Jalur:** Tools & Otomasi · **ID topik:** 7
- **Tanggal studi:** 2026-11-22 (Ronde 2 dari 3 — ulangi sampai Mahir)
- **Status:** Ronde 2 SELESAI — workflow History → Repeater dibuktikan lewat lab IDOR lokal.
- **Ronde 1:** `lesson-07-burp-ronde-1.md` — Proxy + History + Repeater + Intruder (Sniper) di Toko Lab (`/search`, `/product`).

> ⚠️ **SUBSTITUSI JUJUR — BACA DULU:** Burp Suite **TIDAK tersedia di VM ini** (aplikasi GUI, tidak terinstal), dan lab PortSwigger "User ID controlled by request parameter" butuh browser + Burp asli — jadi lesson ini mengerjakan **versi LOKAL-nya** dengan tool pengganti ronde 1 yang saya tulis sendiri (Python stdlib, di `lab-07/`). **Saya tidak memakai Burp Suite sama sekali.** Semua output di file ini adalah **output asli hasil run**, bukan karangan. Data pengguna di lab ini PALSU (`[EMAIL-REDACTED]`, `LAB-KEY-...`) dan hanya ada di aplikasi lokal milik sendiri.

---

## 1. Fokus ronde 2 (apa yang berbeda dari ronde 1)

Ronde 1 membuktikan **refleksi** (`/search?q=<script>...`) dan **enumerasi id produk** (`/product?id=1→2→999→abc`) — satu dugaan, satu pasangan baseline-vs-modifikasi. Ronde 2 memakai workflow yang sama untuk satu **kasus utuh ala PortSwigger Web Security Academy**: lab "User ID controlled by request parameter" — parameter `?id=` di halaman akun menentukan data siapa yang tampil, tanpa memeriksa apakah `id` itu milik pengguna yang login. Itu pola **IDOR** (Insecure Direct Object Reference).

Alur yang dipraktikkan (persis alur Burp asli):

```
1. BROWSING NORMAL lewat proxy  -> request terekam di History
2. BACA HISTORY                 -> temukan GET /my-account?id=wiener
3. SEND TO REPEATER             -> request itu dikirim ulang apa adanya (baseline)
4. REPEATER: ubah SATU hal      -> id=carlos, id=administrator, id=peter, id=wiener (kontrol)
5. BANDINGKAN                   -> status + panjang + ISI respons, berdampingan
```

---

## 2. Lab yang dibangun (lokal saja)

Aplikasi lab ronde 1 (`lab-07/app.py`, Toko Lab di `http://127.0.0.1:18007`) **diperluas** dengan satu endpoint baru — endpoint lama (`/`, `/search`, `/product`) tidak diubah dan diverifikasi masih bekerja setelah perubahan (lihat §5.4):

| File | Perubahan ronde 2 |
|---|---|
| `lab-07/app.py` | + endpoint `GET /my-account?id=...` dan kamus `USERS` (wiener, carlos, administrator). **Sengaja rentan:** server memakai `?id=` apa adanya; cookie `session=...` hanya dibaca untuk ditampilkan ("Login sebagai: ..."), **tidak** dipakai untuk otorisasi. `id` yang tidak ada → 404. |
| `lab-07/repeater.py` | + opsi `--cookie` (ronde 1 tidak butuh cookie; ronde 2 harus membawa sesi login wiener ke Repeater, seperti request asli di History). Fungsi `send()` kini menerima header. |
| `lab-07/repeater_idor.py` | **Baru.** Driver iterasi Repeater ronde 2: baseline → 4 iterasi terkontrol → tabel perbandingan → kesimpulan. |
| `lab-07/history.jsonl` | + entri **#5** (tangkapan proxy ronde 2). Entri #1–#4 ronde 1 tidak diubah. |
| `lab-07/repeater-myaccount-carlos.txt` | Output `repeater.py --path /my-account?id=wiener --modify id=carlos --cookie session=wiener`. |
| `lab-07/repeater-idor-output.txt` | Output lengkap `repeater_idor.py` (baseline + 4 iterasi + tabel). |

**Batas keamanan (tidak berubah dari ronde 1):** `proxy.py` hanya meneruskan ke `127.0.0.1:18007` (host lain → 403); `repeater.py` / `repeater_idor.py` hanya mengirim ke `127.0.0.1:18007`. **Tidak ada request apa pun ke target luar.** "Login" di sini hanya cookie lokal `session=wiener` — tidak ada akun, kredensial, atau sesi nyata.

Cara menjalankan ulang:

```bash
cd ~/workspace/brio-belajar/bounty-security/2026-11-22/lab-07
python3 app.py            # terminal 1 — app lab (termasuk /my-account) di 127.0.0.1:18007
python3 -u proxy.py       # terminal 2 — proxy pengganti di 127.0.0.1:18080
# terminal 3 — tangkap request lewat proxy (kosongkan NO_PROXY agar curl tidak bypass proxy):
export NO_PROXY= no_proxy=
curl -x http://127.0.0.1:18080 -H "Cookie: session=wiener" \
  "http://127.0.0.1:18007/my-account?id=wiener"
# kirim ke Repeater (satu modifikasi) + 4 iterasi terkontrol:
python3 repeater.py --path "/my-account?id=wiener" --modify id=carlos --cookie "session=wiener"
python3 repeater_idor.py
```

---

## 3. Langkah 1 — Tangkap request lewat proxy (History)

Perintah (22 Nov 2026 ~10:38 WIB, `NO_PROXY` dikosongkan seperti pelajaran ronde 1):

```bash
curl -x http://127.0.0.1:18080 -H "Cookie: session=wiener" \
  "http://127.0.0.1:18007/my-account?id=wiener"
```

Respons yang kembali lewat proxy (apa adanya):

```html
<!doctype html><html><head><meta charset=utf-8><title>My Account</title></head><body><h1>My Account</h1><p>Login sebagai: wiener</p><p>Username: Wiener</p><p>Email: [EMAIL-REDACTED]</p><p>API key: LAB-KEY-wiener-1111</p></body></html>
```

Entri History baru di `history.jsonl` (analog **Proxy > HTTP history** Burp):

```json
{"#": 5, "time": "2026-11-22T03:38:14", "method": "GET", "url": "http://127.0.0.1:18007/my-account?id=wiener", "status": 200, "length": 234, "mime": "text/html; charset=utf-8", "ms": 1.8}
```

Log proxy (`proxy-ronde2.log`):

```
#5   GET  /my-account?id=wiener                         -> 200  234 byte  1.8 ms
```

Yang penting dari langkah ini: dari History terlihat **parameter `?id=wiener` ada di URL** dan responsnya menampilkan data akun — dua sinyal yang membuat request ini layak dikirim ke Repeater. Tanpa History, hunter harus menebak-nebak endpoint mana yang memakai parameter id. Di sinilah History bekerja: bukan sekadar rekaman, melainkan **daftar kandidat pengujian**.

Catatan jujur: percobaan `curl` langsung pertama ke app (tanpa proxy, <1,5 detik setelah app dinyalakan) mengembalikan kosong — kemungkinan app belum siap menerima koneksi saat itu. Tes ulang setelahnya mengembalikan `direct: 200 234 byte`, jadi ini soal waktu start-up, bukan soal lab. Saya mencatatnya karena "kosong lalu 200" adalah jenis anomali yang harus diperiksa ulang, bukan diabaikan.

---

## 4. Langkah 2 — Kirim ke Repeater, satu modifikasi (`repeater.py`)

Perintah:

```bash
python3 repeater.py --path "/my-account?id=wiener" --modify id=carlos --cookie "session=wiener"
```

Output asli (juga tersimpan di `repeater-myaccount-carlos.txt`):

```
--- BASELINE ---
GET /my-account?id=wiener
-> 200 | panjang respons: 234 byte
   cuplikan: ...<p>Login sebagai: wiener</p><p>Username: Wiener</p><p>Email: [EMAIL-REDACTED]</p><p>API key: LAB-KEY-wiener-1111</p>

--- MODIFIKASI (id=carlos) ---
GET /my-account?id=carlos
-> 200 | panjang respons: 234 byte
   cuplikan: ...<p>Login sebagai: wiener</p><p>Username: Carlos</p><p>Email: [EMAIL-REDACTED]</p><p>API key: LAB-KEY-carlos-2222</p>

Kesimpulan: respons BERBEDA
```

Bukti pertama IDOR sudah ada di sini: **sesi login tetap `wiener`** ("Login sebagai: wiener" tidak berubah), tapi data yang tampil berubah menjadi **Carlos** — termasuk email dan API key palsunya. Server tidak memeriksa apakah `id` yang diminta sama dengan pengguna yang login.

**Detail yang mudah terlewat — dan justru pelajaran ronde 2:** respons `id=carlos` panjangnya **sama persis** dengan baseline (234 byte). Kalau hunter hanya menyortir berdasarkan Length (seperti kebiasaan membaca tabel Intruder), kedua baris ini terlihat identik dan temuan ini lolos. Yang membedakan hanyalah **isi** respons (nama/email/key). Ronde 1 sudah memberi peringatan serupa (panjang 157 byte muncul di 200 maupun 404); ronde 2 membuktikannya pada kasus nyata: **status + panjang + isi harus dibaca bersama**.

---

## 5. Langkah 3 — Empat iterasi terkontrol di Repeater (`repeater_idor.py`)

Satu modifikasi belum cukup untuk laporan: bisa saja `carlos` adalah satu-satunya id lain yang "kebetulan" bisa diakses, atau responsnya memang selalu menampilkan pengguna mana pun. Karena itu iterasi dilanjutkan dengan **satu perubahan per kiriman**, selalu dengan cookie sesi yang sama (`session=wiener`):

```bash
python3 repeater_idor.py --tee repeater-idor-output.txt
```

Output asli (lengkap, tersimpan di `repeater-idor-output.txt`):

```
--- BASELINE ---
GET /my-account?id=wiener   [Cookie: session=wiener]
-> 200 | panjang respons: 234 karakter
   data tampil: Login sebagai: wiener | Username: Wiener | Email: [EMAIL-REDACTED] | API key: LAB-KEY-wiener-1111

--- ITERASI #1 id=carlos (pengguna lain) ---
GET /my-account?id=carlos   [Cookie: session=wiener]
-> 200 | panjang respons: 234 karakter
   data tampil: Login sebagai: wiener | Username: Carlos | Email: [EMAIL-REDACTED] | API key: LAB-KEY-carlos-2222
   vs baseline: BERBEDA — data pengguna lain tampil!

--- ITERASI #2 id=administrator (pengguna istimewa) ---
GET /my-account?id=administrator   [Cookie: session=wiener]
-> 200 | panjang respons: 239 karakter
   data tampil: Login sebagai: wiener | Username: Administrator | Email: [EMAIL-REDACTED] | API key: LAB-KEY-admin-9999
   vs baseline: BERBEDA — data pengguna lain tampil!

--- ITERASI #3 id=peter (tidak ada di lab) ---
GET /my-account?id=peter   [Cookie: session=wiener]
-> 404 | panjang respons: 163 karakter
   data tampil: Pengguna id=peter tidak ada.
   vs baseline: BERBEDA — id tidak ada (404), bukan data pengguna lain

--- ITERASI #4 id=wiener (KONTROL — diri sendiri) ---
GET /my-account?id=wiener   [Cookie: session=wiener]
-> 200 | panjang respons: 234 karakter
   data tampil: Login sebagai: wiener | Username: Wiener | Email: [EMAIL-REDACTED] | API key: LAB-KEY-wiener-1111
   vs baseline: SAMA (kontrol terkonfirmasi)
```

### 5.1 Tabel perbandingan (4 percobaan + baseline)

| Percobaan | Status | Panjang | Data yang tampil (sesi login tetap wiener) |
|---|---|---|---|
| Baseline `id=wiener` | 200 | 234 | Wiener · [EMAIL-REDACTED] · LAB-KEY-wiener-1111 |
| #1 `id=carlos` (pengguna lain) | 200 | 234 | **Carlos · [EMAIL-REDACTED] · LAB-KEY-carlos-2222** |
| #2 `id=administrator` (istimewa) | 200 | 239 | **Administrator · [EMAIL-REDACTED] · LAB-KEY-admin-9999** |
| #3 `id=peter` (tidak ada) | 404 | 163 | "Pengguna id=peter tidak ada." |
| #4 `id=wiener` (KONTROL) | 200 | 234 | Identik dengan baseline (Wiener) |

Ringkasan dari driver: **2 dari 3 id yang diubah mengembalikan 200 + data pengguna lain** meski sesi login tetap wiener (carlos, administrator). Id yang tidak ada → 404. Kontrol `id=wiener` → identik dengan baseline. Pola ini = **IDOR** di aplikasi lab lokal yang sengaja dibuat rentan: server percaya `?id=` dan mengabaikan sesi.

### 5.2 Mengapa tiap iterasi ada (bukan sekadar mengulang)

- **#1 carlos** — membuktikan parameter `id` memang mengontrol data yang tampil (bukan sekadar direfleksikan di URL).
- **#2 administrator** — membuktikan dampaknya meluas ke akun istimewa, bukan hanya sesama pengguna biasa. Dalam laporan nyata, inilah yang menaikkan severity: data admin yang bocor lebih berat daripada data pengguna biasa.
- **#3 peter (tidak ada)** — membuktikan server **memvalidasi keberadaan** id (404 untuk yang tidak ada), jadi 200 untuk carlos/administrator bukan perilaku "apa pun dikembalikan 200". Tanpa iterasi ini, triager bisa berargumen respons 200 adalah perilaku default aplikasi.
- **#4 wiener (kontrol)** — membuktikan baseline masih stabil di akhir rangkaian: tidak ada perubahan keadaan (sesi kedaluwarsa, server berubah) yang mengacaukan perbandingan. Kontrol yang identik dengan baseline membuat perbedaan pada #1/#2 bisa diatribusikan **hanya** ke perubahan `id`.

### 5.3 Kesimpulan (5 baris, sesuai tugas)

1. **History penting karena ia yang menunjukkan parameter rentan ini:** tanpa rekaman `GET /my-account?id=wiener` di History, hunter tidak tahu ada parameter `id` yang menentukan data akun — History mengubah tebakan menjadi daftar kandidat yang terlihat (method, URL, parameter, status, panjang).
2. **Repeater lebih tepat daripada sekadar mengubah URL di browser** karena ia memberi kontrol penuh atas request: cookie sesi yang sama (`session=wiener`) dikirim di setiap iterasi, satu perubahan per kiriman, dan respons baseline vs modifikasi bisa dibandingkan berdampingan tanpa mengganggu alur browser (tanpa navigasi ulang, tanpa kehilangan state halaman, tanpa tercampur request lain).
3. **Batas bukti dari lab ini:** yang terbukti adalah pola IDOR di aplikasi lokal yang **sengaja dibuat rentan** — server mengabaikan sesi dan percaya `?id=`. Ini bukan bukti bahwa pola yang sama ada di aplikasi nyata mana pun, dan bukan bukti dampak di luar lab (tidak ada data sungguhan yang bocor; semua data palsu).
4. Satu hal lagi yang lab ini buktikan secara negatif: panjang respons yang sama (234 byte untuk wiener dan carlos) **tidak berarti respons yang sama** — bukti IDOR di sini hanya terlihat dengan membaca isi, bukan dengan menyortir panjang.
5. Untuk laporan bounty nyata, bukti ini masih perlu dilengkapi langkah reproduksi bernomor + request mentah lengkap (method, URL, header Cookie) supaya triager bisa menempelkannya ke Repeater-nya sendiri dan mendapat respons yang sama — lihat §7.

### 5.4 Verifikasi ronde 1 tidak rusak + penutupan lab

Setelah perubahan `app.py`, endpoint ronde 1 dites ulang terhadap server yang sama: `/search?q=jaket` → 200, `/product?id=1` → 200. Setelah semua run selesai, **kedua server lab dimatikan** (app `127.0.0.1:18007` dan proxy `127.0.0.1:18080`); tes koneksi setelah kill mengembalikan 000 (koneksi ditolak) — tidak ada server lab yang tertinggal berjalan.

Catatan angka: di endpoint `/my-account` ini, panjang **byte** (proxy: 234) sama dengan panjang **karakter** (repeater: 234) karena halamannya hanya berisi ASCII — berbeda dengan ronde 1 (`/search?q=jaket`: 265 byte vs 261 karakter, selisih dari tanda "—" multibyte). Keduanya benar; yang penting konsisten memakai satu cara hitung saat membandingkan.

---

## 6. Yang bisa saya jelaskan ulang (uji pemahaman sendiri)

1. **Apa itu IDOR, dalam satu kalimat?** Server memakai identifier dari request (`?id=carlos`) untuk mengambil data, tanpa memeriksa apakah identifier itu milik pengguna yang sedang login.
2. **Mengapa cookie sesi tidak menyelamatkan aplikasi lab ini?** Karena server hanya *membaca* cookie untuk ditampilkan ("Login sebagai: wiener"), bukan *memeriksanya* terhadap `id` yang diminta. Otorisasi yang benar: abaikan `?id=` dari klien, ambil identitas dari sesi server-side, dan tolak bila tidak cocok.
3. **Mengapa kontrol (id=wiener di akhir) wajib ada?** Karena tanpa kontrol, tidak bisa dibuktikan bahwa perbedaan respons disebabkan oleh perubahan `id` — bisa saja sesi berubah atau server berubah keadaan di tengah rangkaian.
4. **Mengapa id yang tidak ada (404) penting untuk laporan?** Karena ia membuktikan server membedakan "ada" vs "tidak ada" — jadi 200 untuk carlos/administrator adalah akses yang berhasil, bukan halaman default yang selalu 200.
5. **Kapan Repeater tidak cukup dan Intruder yang dipakai?** Saat satu nilai menarik tapi perlu diuji **banyak** nilai (mis. enumerasi `id=1..1000` atau daftar username) — Intruder menemukan anomali massal, lalu anomali itu dibuktikan satu per satu di Repeater. Di ronde 2 ini hanya ada 3 pengguna lab, jadi Repeater manual sudah cukup dan lebih terkontrol.
6. **Apa beda "parameter direfleksikan" (ronde 1) dengan "parameter mengontrol data" (ronde 2)?** Refleksi = nilai kembali di respons (kandidat XSS). Kontrol data = nilai menentukan **data siapa** yang dikembalikan (kandidat IDOR). Keduanya ditemukan dari History, dibuktikan di Repeater — bedanya pada apa yang dibandingkan.

---

## 7. Kuis Space

**Pertanyaan:** Di lab, History menunjukkan `GET /my-account?id=wiener`; kirim ke Repeater, ubah ke `id=carlos` → 200 + data carlos. Langkah hunter paling tepat berikutnya?

**Jawaban benar: opsi 2** — Uji ulang di Repeater dengan beberapa id berbeda — id pengguna lain yang diketahui di lab, id yang tidak ada, id sendiri sebagai kontrol — bandingkan status code dan isi respons, catat bukti hanya dari lab sebagai dasar laporan.

**Verifikasi jawaban (bukan sekadar hafalan — lab ronde 2 ini MELAKUKAN persis opsi 2):**

| Bagian opsi 2 | Yang dilakukan di lab (§5) | Hasil |
|---|---|---|
| id pengguna lain yang diketahui | #1 `id=carlos`, #2 `id=administrator` | 200 + data carlos / administrator, sesi tetap wiener |
| id yang tidak ada | #3 `id=peter` | 404 "Pengguna id=peter tidak ada." |
| id sendiri sebagai kontrol | #4 `id=wiener` | 200, identik dengan baseline |
| bandingkan status + isi respons | Tabel §5.1 (status, panjang, data tampil) | Perbedaan hanya terlihat di isi untuk carlos (panjang sama 234) |
| catat bukti hanya dari lab | Semua output di `repeater-idor-output.txt`, `history.jsonl` entri #5 | Tidak ada klaim tentang aplikasi di luar lab |

Alasan opsi lain salah (menurut logika yang sama): berhenti di satu percobaan carlos saja belum membuktikan pola (bisa jadi kebetulan/satu kasus khusus); langsung melapor tanpa kontrol dan tanpa id-tidak-ada membuat triager tidak bisa membedakan akses berhasil dari perilaku default aplikasi.

---

## 8. Jurnal

- **Konsep yang dikuasai:** workflow History → Repeater untuk IDOR/parameter tampering (temukan parameter di History → baseline di Repeater → satu perubahan per kiriman → bandingkan status + panjang + isi); peran kontrol dan id-tidak-ada sebagai pembanding; jebakan "panjang sama = respons sama"; otorisasi server-side vs cookie yang hanya ditampilkan.
- **Prasyarat terpenuhi:** ronde 1 (Proxy/History/Repeater), HTTP mentah, status code, parameter query; Python stdlib untuk lab pengganti.
- **Bukti lab:** `lab-07/` — `app.py` (+endpoint `/my-account`, data palsu wiener/carlos/administrator), `repeater.py` (+`--cookie`), `repeater_idor.py` (baru), `history.jsonl` (entri #5), `proxy-ronde2.log`, `repeater-myaccount-carlos.txt`, `repeater-idor-output.txt`. Semua run terhadap `127.0.0.1` saja; server lab dimatikan setelah run.
- **Keterbatasan yang diakui:** tidak memakai Burp Suite asli (tidak tersedia di VM) dan tidak mengerjakan lab PortSwigger yang sebenarnya (butuh browser + Burp); lab pengganti tidak meniru Intercept on, CA HTTPS, maupun UI Target Scope. Bukti IDOR hanya berlaku untuk aplikasi lab lokal yang sengaja dibuat rentan — bukan bukti tentang aplikasi nyata mana pun.
- **Ronde berikutnya (Ronde 3 — Mahir):** tulis **laporan triage-ready lengkap** dari temuan IDOR lab ini (request mentah baseline + modifikasi, respons sebelum/sesudah, langkah reproduksi bernomor, dampak yang terbukti, scope) + perbaiki aplikasi lab (versi aman: abaikan `?id=`, pakai identitas dari sesi) dan buktikan di Repeater bahwa `id=carlos` sebagai wiener kini ditolak — menutup lingkaran temukan → buktikan → laporkan → perbaiki → verifikasi.
