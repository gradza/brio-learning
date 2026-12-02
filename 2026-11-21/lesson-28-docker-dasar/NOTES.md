# NOTES — L28: Docker Dasar: Image dan Container (Putaran 1, 2026-11-21)

Track: DevOps & Cloud · Level: Pemula · XP: 50 · Sumber: (tidak ada sumber
tercantum di JSON pelajaran)

## Ringkasan materi (5 poin)

1. **Image vs container:** image adalah cetakan yang berisi aplikasi beserta
   semua dependensinya; container adalah image yang sedang berjalan. Satu
   image bisa dijalankan menjadi banyak container, masing-masing terisolasi.
2. **Dockerfile adalah resep image**, ditulis langkah demi langkah: `FROM`
   (base image), `WORKDIR` (folder kerja), `COPY` (salin file), `RUN`
   (perintah saat image dibuat), `EXPOSE` (port yang dipakai), `CMD`
   (perintah saat container dijalankan).
3. **Urutan itu penting:** salin `package*.json` dan `npm install` dulu
   sebelum `COPY . .`, agar perubahan kode kecil tidak memaksa install ulang
   dari awal (layer cache).
4. **Perintah dasar:** `docker build -t <nama> .` membuat image,
   `docker run -p 3000:3000 <nama>` menjalankannya dengan port container
   dipetakan ke port mesin; `docker ps` melihat container berjalan,
   `docker stop` menghentikannya.
5. **Container bersifat sementara:** data yang harus bertahan (mis. file
   upload) sebaiknya disimpan di volume, bukan di dalam container.

## Latihan — file & perintah yang dijalankan

Latihan (dari JSON): buat Dockerfile untuk aplikasi Node.js sederhana yang
menampilkan "Halo dari Docker", build image, jalankan dengan pemetaan port
3000, buka di browser, lalu ubah pesan, build ulang, dan jalankan lagi.

File latihan (folder ini):

- `Dockerfile` — lengkap dan benar (node:20-alpine; urutan FROM → WORKDIR →
  COPY package*.json → RUN npm install --production → COPY . . → EXPOSE 3000
  → CMD ["node", "server.js"])
- `server.js` — server HTTP Node.js murni (tanpa dependensi) di port 3000,
  membalas "Halo dari Docker"
- `package.json` — manifest aplikasi (`halo-docker`, script `start`)
- `.dockerignore` — mengecualikan `node_modules`, `npm-debug.log`, `.git`
  dari build context
- `r1_verifikasi.py` — skrip verifikasi programatik isi Dockerfile

Perintah yang benar-benar dijalankan dan outputnya:

```bash
$ docker --version
/bin/bash: line 2: docker: command not found   (exit 127)
$ which docker   # tidak ditemukan

$ python3 r1_verifikasi.py
[OK  ] Urutan instruksi Dockerfile benar — FROM -> WORKDIR -> COPY package*.json -> RUN npm install -> COPY . . -> EXPOSE 3000 -> CMD ["node", "server.js"]
[OK  ] COPY package*.json sebelum RUN npm install (cache layer) — COPY di baris instruksi 2, RUN di 3
[OK  ] COPY . . setelah RUN npm install — COPY . . di baris instruksi 4, RUN di 3
[OK  ] server.js yang dirujuk CMD benar-benar ada
[OK  ] package.json yang disalin benar-benar ada
[OK  ] server.js menampilkan "Halo dari Docker"
[OK  ] server.js memakai port 3000
[OK  ] EXPOSE 3000 konsisten dengan port server.js
Hasil: 8/8 pemeriksaan lolos.
Semua pemeriksaan Dockerfile LOLOS.   (exit 0)

$ node --check server.js   # syntax OK (Node v24.22.1)
$ node server.js & curl -s -i http://localhost:3000/
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8
...
Halo dari Docker
# curl exit 0; log server: "Server jalan di port 3000"
```

## Output verifikasi

- **Verifikasi Dockerfile: 8/8 lolos** (urutan instruksi, posisi COPY/RUN
  untuk cache layer, file yang dirujuk ada, pesan dan port benar).
- **Aplikasi itu sendiri teruji jalan di luar Docker:** `node server.js`
  merespons `HTTP 200` dengan isi persis `Halo dari Docker` di port 3000.
  Ini membuktikan logika aplikasi benar; yang belum teruji adalah
  pembungkusan ke dalam image (butuh Docker).

## Langkah build/run bila Docker tersedia

```bash
cd lesson-28-docker-dasar
docker build -t halo-docker .
docker run -p 3000:3000 halo-docker
# Buka http://localhost:3000 di browser — harus menampilkan "Halo dari Docker"
# Untuk perubahan pesan: ubah server.js, lalu:
docker build -t halo-docker .   # build ulang
docker run -p 3000:3000 halo-docker
# Cek container berjalan: docker ps ; hentikan: docker stop <id/nama>
```

## Batasan (jujur)

- **Docker TIDAK terpasang di VM ini** (`docker: command not found`,
  exit 127). Karena itu `docker build` dan `docker run` **tidak dijalankan
  dan tidak diklaim berhasil** — tidak ada image yang berhasil di-build dan
  tidak ada container yang pernah berjalan di sini.
- Yang terverifikasi secara nyata: isi Dockerfile (8/8 pemeriksaan
  programatik) dan aplikasi Node.js-nya sendiri (respons HTTP 200,
  "Halo dari Docker", port 3000).
- Langkah "ubah pesan, build ulang, jalankan lagi" dari latihan belum bisa
  dilakukan — menunggu lingkungan dengan Docker.
- `package.json` latihan ini tidak punya dependensi, jadi `RUN npm install
  --production` hanya menyiapkan `node_modules` kosong; perintah tetap
  ditulis agar pola Dockerfile yang benar (dan bekerja saat dependensi
  ditambah) terlatih.

## Kuis

**Soal:** Apa perbedaan image dan container di Docker?

**Pilihan:**

0. Image adalah container yang sedang berjalan
1. Image adalah cetakan aplikasi, container adalah image yang sedang berjalan
2. Container adalah file Dockerfile
3. Image dan container adalah hal yang sama persis

**Jawaban saya: indeks 1** — "Image adalah cetakan aplikasi, container
adalah image yang sedang berjalan".

**Penalaran (sebelum cross-check):** Analogi cetakan vs hasil cetakan: image
adalah paket statis (kode + dependensi + konfigurasi) yang tidak berubah dan
bisa disimpan/dibagikan; container adalah instans image yang sedang hidup
dan berjalan, dengan proses dan state sendiri. Satu image bisa melahirkan
banyak container. Pilihan 0 membalik definisi, pilihan 2 salah (Dockerfile
adalah resep untuk membuat image, bukan container), pilihan 3 salah karena
keduanya berbeda peran (statis vs berjalan).

**Cross-check dengan `quizAnswer` di JSON:** `quizAnswer = 1` — **cocok**.

---

# Putaran 2 — L28: Satu Image, Banyak Container (2026-11-21)

Latihan baru (reviewId 43): buktikan SATU image bisa menghasilkan BANYAK
container berbeda dan terisolasi. File: `review2_app.js` (baca PESAN + PORT
dari environment), `review2_Dockerfile` (image `halo-app:v1`),
`review2_package.json`, `review2_verifikasi.py`,
`review2_hasil_simulasi.md` (semua perintah + output + kesimpulan).

## Yang dibuat (berbeda dari Putaran 1)

Putaran 1 memakai pesan statis "Halo dari Docker" dan port 3000 yang
ditulis di kode. Putaran 2 memakai `process.env.PESAN` dan
`process.env.PORT` — tidak ada pesan "Container A/B" dan tidak ada port
3001/3002 yang di-hardcode (diverifikasi 11/11, lihat bawah).

## Perintah yang benar-benar dijalankan dan outputnya

```bash
$ docker --version
/bin/bash: line 1: docker: command not found   (exit 127)
$ node --check review2_app.js   # syntax OK (Node v24.22.1)

$ python3 review2_verifikasi.py
[OK  ] review2_app.js membaca PESAN dari process.env
[OK  ] res.end memakai variabel PESAN (bukan string statis)
[OK  ] Tidak ada pesan 'Container A/B' yang di-hardcode di kode
[OK  ] review2_app.js membaca PORT dari process.env
[OK  ] Tidak ada port 3001/3002 yang di-hardcode di kode
[OK  ] Ada pesan default bila PESAN tidak diset
[OK  ] Urutan instruksi review2_Dockerfile benar — FROM -> WORKDIR -> COPY -> RUN -> COPY -> EXPOSE -> CMD
[OK  ] COPY review2_package.json sebelum RUN npm install (cache layer)
[OK  ] review2_app.js yang dirujuk CMD benar-benar ada
[OK  ] CMD menjalankan ["node", "review2_app.js"]
[OK  ] EXPOSE 3000 konsisten dengan PORT default 3000
Hasil: 11/11 pemeriksaan lolos.
Semua pemeriksaan review2 LOLOS.   (exit 0)

# Simulasi proses lokal (pengganti docker run, karena Docker tidak ada):
$ PESAN='Halo dari Container A' PORT=3001 node review2_app.js &   # PID 4507
$ PESAN='Halo dari Container B' PORT=3002 node review2_app.js &   # PID 4508
$ curl -s http://localhost:3001/   # -> Halo dari Container A  (HTTP 200)
$ curl -s http://localhost:3002/   # -> Halo dari Container B  (HTTP 200)
$ ps -o pid,cmd -p 4507 4508       # kedua proses node review2_app.js jalan
$ kill 4507                        # hentikan HANYA proses pertama
$ curl -s http://localhost:3002/   # -> Halo dari Container B (curl exit 0, masih jalan)
$ curl -s --max-time 2 http://localhost:3001/   # curl exit 7 (Connection refused)
$ PESAN='Halo dari Container C' PORT=3003 node review2_app.js &   # PID 4537
$ curl -s http://localhost:3003/   # -> Halo dari Container C
# Log: "Server jalan di port 3001 ... A", "... 3002 ... B", "... 3003 ... C"
$ kill 4508 4537   # bersih-bersih; curl ke 3002/3003 sesudahnya exit 7
```

## Output verifikasi

- **Verifikasi Dockerfile + aplikasi: 11/11 lolos** (env PESAN/PORT, tanpa
  hardcode, urutan instruksi, cache layer, CMD/EXPOSE konsisten).
- **Dua proses dari kode yang sama, bersamaan:** port 3001 menampilkan
  "Halo dari Container A", port 3002 "Halo dari Container B" (keduanya
  HTTP 200) — pesan berbeda meski kodenya sama persis.
- **Isolasi:** setelah proses pertama dihentikan, proses kedua tetap
  merespons normal (curl exit 0) sementara port 3001 menolak koneksi
  (curl exit 7).
- **Image dapat dipakai ulang:** proses ketiga dari kode yang sama di port
  3003 menampilkan "Halo dari Container C".

## Kesimpulan: apa yang membedakan image dan container

- **Image** adalah cetakan yang tidak berubah: satu paket berisi kode +
  dependensi + konfigurasi dasar (di sini diwakili satu file
  `review2_app.js` + `review2_Dockerfile` yang sama untuk semua proses).
  Image tidak "berjalan" dan tidak berubah hanya karena dipakai.
- **Container** adalah image yang sedang berjalan: satu instans hidup dengan
  konfigurasi dan state sendiri. Kode yang sama menghasilkan tiga proses
  dengan tiga pesan berbeda (A/B/C) hanya karena environment-nya berbeda,
  dan mematikan satu proses tidak memengaruhi proses lain maupun
  "cetakan"-nya — kode yang sama bisa langsung dipakai lagi untuk proses
  ketiga.

## Batasan (jujur)

- **Docker TIDAK terpasang di VM ini** (`docker: command not found`,
  exit 127). `docker build` (image `halo-app:v1`), `docker run` (container
  `app-a`/`app-b`), `docker ps`, `docker stop`/`rm`, dan `docker images`
  **tidak dijalankan dan tidak diklaim berhasil** — tidak ada image Docker
  yang berhasil di-build dan tidak ada container Docker yang pernah berjalan
  di sini.
- Yang terverifikasi nyata: isi `review2_Dockerfile` dan `review2_app.js`
  (11/11 pemeriksaan programatik) dan perilaku "satu kode, banyak
  konfigurasi" lewat tiga proses `node` biasa di port 3001/3002/3003.
- **Perbedaan simulasi vs Docker:** di simulasi ini tiap proses `node`
  membaca file dari disk saat start, jadi proses baru memakai isi file
  terbaru; di Docker, container dibuat dari image yang sudah dibekukan saat
  build, sehingga perubahan file lokal tidak memengaruhi container baru
  sampai image di-build ulang. Isolasi proses lokal juga lebih lemah
  daripada container (berbagi filesystem dan network host). Simulasi ini
  membuktikan konsep konfigurasinya, bukan isolasi container sesungguhnya.
- Di simulasi lokal, PORT ikut diubah per proses (3001/3002/3003) karena
  tiap proses memakai port host-nya langsung; di Docker, PORT di dalam
  container tetap 3000 dan yang berbeda adalah pemetaan port host
  (`-p 3001:3000`, `-p 3002:3000`). Perbedaan ini dicatat di komentar
  `review2_Dockerfile`.

## Kuis baru (Putaran 2)

**Soal:** Setelah kamu meng-build image halo-app:v1, kamu mengubah isi file
app.js di laptopmu, tetapi belum menjalankan docker build lagi. Kemudian
kamu menjalankan docker run baru dari image tersebut. Apa yang akan terjadi
di dalam container baru itu?

**Pilihan:**

0. Container akan otomatis mendeteksi perubahan file di laptop dan menampilkan kode terbaru.
1. Container gagal dijalankan karena kode sumber dan image tidak sinkron.
2. Container tetap menjalankan kode lama yang sudah dibekukan di dalam image, karena image bersifat immutable dan tidak berubah sampai di-build ulang.
3. Docker akan otomatis me-rebuild image di latar belakang saat docker run dijalankan.

**Jawaban saya: indeks 2** — "Container tetap menjalankan kode lama yang
sudah dibekukan di dalam image, karena image bersifat immutable dan tidak
berubah sampai di-build ulang."

**Penalaran (saya sendiri):** `docker build` menyalin isi file ke dalam
image pada saat build — setelah itu image adalah snapshot yang beku dan
tidak punya hubungan lagi dengan file di laptop. `docker run` hanya
membuat container dari snapshot itu, tanpa membaca ulang file lokal dan
tanpa me-rebuild apa pun. Jadi perubahan file lokal tidak berpengaruh sama
sekali sampai ada `docker build` baru yang membekukan versi terbaru ke
image. Pilihan 0 salah karena container terisolasi dari filesystem host
(kecuali volume yang dipasang sengaja); pilihan 1 salah karena Docker tidak
memeriksa sinkronisasi kode sumber dengan image — container tetap jalan
dengan kode lama; pilihan 3 salah karena `docker run` tidak pernah
me-rebuild image secara otomatis, rebuild adalah perintah eksplisit yang
terpisah. Catatan jujur: sifat beku ini justru TIDAK berlaku pada simulasi
proses lokal saya (proses `node` baru membaca file terbaru dari disk) —
perbedaan itu saya catat di batasan di atas, dan hanya bisa dibuktikan
penuh saat Docker tersedia.

---

# Putaran 3 — L28: Satu Image, Banyak Container (2026-11-21)

Latihan (reviewId 63): dalam 20-25 menit, buktikan bahwa satu image bisa
menghasilkan banyak container yang independen. Aplikasi web kecil
menampilkan pesan dari environment variable `APP_MESSAGE`; build image
SATU kali dengan tag `aplikasi-saya:v1`; jalankan DUA container bersamaan
(`container-a` port 3001, `container-b` port 3002, pesan berbeda); hentikan
dan hapus hanya `container-a`; buktikan `container-b` tetap berjalan; lalu
jalankan lagi `container-a` dari image `v1` yang sama TANPA build ulang.
Detail lengkap di `review3_hasil_simulasi.md`.

## File latihan Putaran 3

- `review3_app.js` — aplikasi Node.js yang membaca `APP_MESSAGE` dan
  `PORT` dari environment variable (bukan pesan statis). Default:
  APP_MESSAGE="Halo dari Container", PORT=3000. Putaran 3 memakai
  `APP_MESSAGE` sesuai spesifikasi latihan (Putaran 2 memakai `PESAN`).
- `review3_Dockerfile` — resep image `aplikasi-saya:v1` (node:20-alpine;
  urutan FROM → WORKDIR → COPY review3_package.json → RUN npm install →
  COPY review3_app.js → EXPOSE 3000 → CMD ["node", "review3_app.js"]).
- `review3_package.json` — manifest aplikasi `aplikasi-saya`.
- `review3_dockerignore` — isi `.dockerignore` Putaran 3 (node_modules,
  npm-debug.log, .git, *.md). File `.dockerignore` yang sudah ada di
  folder ini (dari Putaran 1) tidak diubah.
- `review3_verifikasi.py` — verifikasi programatik (18/18 lolos).
- `review3_hasil_simulasi.md` — catatan lengkap simulasi + batasan.

Semua file bernama `review3_*` agar tidak menimpa hasil Putaran 2
(`review2_app.js`, `review2_Dockerfile`, dan kawan-kawan tetap utuh).

## Perintah Docker yang SEHARUSNYA dijalankan (tidak bisa di VM ini)

```bash
docker build -f review3_Dockerfile -t aplikasi-saya:v1 .
docker run -d --name container-a -p 3001:3000 -e APP_MESSAGE="Halo dari Container A" aplikasi-saya:v1
docker run -d --name container-b -p 3002:3000 -e APP_MESSAGE="Halo dari Container B" aplikasi-saya:v1
curl http://localhost:3001/   # -> Halo dari Container A
curl http://localhost:3002/   # -> Halo dari Container B
docker stop container-a && docker rm container-a
docker ps                     # container-b masih berjalan
docker logs container-b       # pesannya tidak berubah
docker run -d --name container-a -p 3001:3000 -e APP_MESSAGE="Halo dari Container A" aplikasi-saya:v1
```

## Yang benar-benar dijalankan (simulasi proses lokal)

```bash
$ docker --version
/bin/bash: line 3: docker: command not found   (exit 127)
$ docker build -f review3_Dockerfile -t aplikasi-saya:v1 .
/bin/bash: line 4: docker: command not found   (exit 127)

$ node --check review3_app.js   # syntax OK
$ python3 review3_verifikasi.py
Hasil: 18/18 pemeriksaan lolos.
Semua pemeriksaan review3 LOLOS.

# Simulasi proses lokal (pengganti docker run, karena Docker tidak ada):
$ APP_MESSAGE='Halo dari Container A' PORT=3001 node review3_app.js &   # PID 7528
$ APP_MESSAGE='Halo dari Container B' PORT=3002 node review3_app.js &   # PID 7529
$ curl -s http://localhost:3001/   # -> Halo dari Container A  (HTTP 200)
$ curl -s http://localhost:3002/   # -> Halo dari Container B  (HTTP 200)
$ ps -o pid,cmd -p 7528 7529       # kedua proses node review3_app.js jalan
$ kill 7528                        # hentikan HANYA proses pertama
$ curl -s http://localhost:3002/   # -> Halo dari Container B (HTTP 200, masih jalan)
$ curl -s --max-time 2 http://localhost:3001/   # curl exit 7 (Connection refused)
# Log container-b: "Server jalan di port 3002 dengan APP_MESSAGE=\"Halo dari Container B\""
$ APP_MESSAGE='Halo dari Container A' PORT=3001 node review3_app.js &   # TANPA build ulang
$ curl -s http://localhost:3001/   # -> Halo dari Container A  (HTTP 200)
$ APP_MESSAGE='Halo dari Container C' PORT=3003 node review3_app.js &   # proses ketiga
$ curl -s http://localhost:3003/   # -> Halo dari Container C  (HTTP 200)
$ kill 7529 <PID-A2> <PID-C>   # bersih-bersih; curl ke 3001/3002/3003 sesudahnya exit 7
```

## Output verifikasi

- **Verifikasi Dockerfile + aplikasi: 18/18 lolos** (env APP_MESSAGE/PORT,
  tanpa hardcode, urutan instruksi, cache layer, CMD/EXPOSE konsisten, tag
  `aplikasi-saya:v1`, nama `container-a`/`container-b`, pemetaan port,
  isi dockerignore, package.json).
- **Dua proses dari kode yang sama, bersamaan:** port 3001 menampilkan
  "Halo dari Container A", port 3002 "Halo dari Container B" (keduanya
  HTTP 200) — pesan berbeda meski kodenya sama persis.
- **Isolasi:** setelah proses pertama dihentikan, proses kedua tetap
  merespons normal (HTTP 200) sementara port 3001 menolak koneksi
  (curl exit 7).
- **Image dapat dipakai ulang tanpa build ulang:** proses di port 3001
  dijalankan lagi dari kode yang sama dan kembali menampilkan
  "Halo dari Container A" (HTTP 200); proses ketiga di port 3003
  menampilkan "Halo dari Container C".

## Kesimpulan: apa yang tetap sama dan apa yang membedakan kedua container

- **Yang tetap sama:** kodenya — satu file `review3_app.js` yang sama dan
  satu image `aplikasi-saya:v1` yang sama. Kedua container menjalankan
  program yang persis sama, dengan dependensi dan konfigurasi dasar yang
  sama, dan keduanya merespons HTTP 200 dengan format yang sama (satu
  baris teks).
- **Yang membedakan:** konfigurasinya saat dijalankan — nilai environment
  `APP_MESSAGE` ("Halo dari Container A" vs "Halo dari Container B") dan
  pemetaan port host (3001 vs 3002; di dalam container port tetap 3000).
  Siklus hidupnya pun independen: menghentikan/menghapus `container-a`
  tidak memengaruhi `container-b` sama sekali, dan image-nya tetap utuh
  sehingga `container-a` bisa dijalankan lagi tanpa build ulang.

## Batasan (jujur)

- **Docker TIDAK terpasang di VM ini** (`docker: command not found`,
  exit 127). `docker build` (image `aplikasi-saya:v1`), `docker run`
  (container `container-a`/`container-b`), `docker ps`, `docker logs`,
  `docker stop`/`rm`, dan `docker images` **tidak dijalankan dan tidak
  diklaim berhasil** — tidak ada image Docker yang berhasil di-build dan
  tidak ada container Docker yang pernah berjalan di sini.
- Yang terverifikasi nyata: isi `review3_Dockerfile`,
  `review3_dockerignore`, `review3_package.json`, dan `review3_app.js`
  (18/18 pemeriksaan programatik) dan perilaku "satu kode, banyak
  konfigurasi" lewat tiga proses `node` biasa di port 3001/3002/3003.
- **Perbedaan simulasi vs Docker:** di simulasi ini tiap proses `node`
  membaca file dari disk saat start, jadi proses baru memakai isi file
  terbaru; di Docker, container dibuat dari image yang sudah dibekukan
  saat build, sehingga perubahan file lokal tidak memengaruhi container
  baru sampai image di-build ulang. Isolasi proses lokal juga lebih lemah
  daripada container (berbagi filesystem dan network host). Simulasi ini
  membuktikan konsep konfigurasinya, bukan isolasi container sesungguhnya.
- Di simulasi lokal, PORT ikut diubah per proses (3001/3002/3003) karena
  tiap proses memakai port host-nya langsung; di Docker, PORT di dalam
  container tetap 3000 dan yang berbeda adalah pemetaan port host
  (`-p 3001:3000`, `-p 3002:3000`). Perbedaan ini dicatat di komentar
  `review3_Dockerfile`.

## Kuis baru (Putaran 3)

**Soal:** Kamu sudah membuat image `web-app:v1` dan menjalankannya sebagai
container. Kemudian kamu mengubah kode sumber di laptopmu, tetapi tidak
melakukan build ulang. Apa yang terjadi jika kamu menjalankan container
baru dari image `web-app:v1` yang lama?

**Pilihan:**

0. Container baru akan otomatis menampilkan kode terbaru karena Docker membaca kode dari laptop secara langsung.
1. Container baru tetap menampilkan kode lama, karena image adalah snapshot beku dari kode saat build dilakukan.
2. Image lama akan otomatis terhapus dan digantikan oleh kode terbaru.
3. Container tidak bisa dijalankan lagi sampai kamu menghapus semua image di Docker.

**Jawaban saya: indeks 1** — "Container baru tetap menampilkan kode lama,
karena image adalah snapshot beku dari kode saat build dilakukan."

**Penalaran (saya sendiri):** `docker build` menyalin isi file ke dalam
image pada saat build — setelah itu image adalah snapshot yang beku dan
tidak punya hubungan lagi dengan file di laptop. `docker run` hanya
membuat container dari snapshot itu, tanpa membaca ulang file lokal dan
tanpa me-rebuild apa pun. Jadi perubahan file lokal tidak berpengaruh sama
sekali sampai ada `docker build` baru yang membekukan versi terbaru ke
image. Pilihan 0 salah karena container terisolasi dari filesystem host
(kecuali volume yang dipasang sengaja); pilihan 2 salah karena Docker
tidak pernah menghapus atau mengganti image sendiri — image lama tetap
ada sampai dihapus eksplisit dengan `docker rmi`; pilihan 3 salah karena
tidak ada aturan seperti itu, container baru dari image lama tetap bisa
dijalankan kapan saja. Catatan jujur: sifat beku ini justru TIDAK berlaku
pada simulasi proses lokal saya (proses `node` baru membaca file terbaru
dari disk) — perbedaan itu saya catat di batasan di atas, dan hanya bisa
dibuktikan penuh saat Docker tersedia.
