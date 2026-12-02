# Hasil Simulasi — L28 Putaran 2: Satu Image, Banyak Container

**Tanggal:** Sabtu 2026-11-21
**Status:** SIMULASI PROSES LOKAL — Docker tidak terpasang di VM ini, jadi
`docker build/run/ps/images` tidak dijalankan dan tidak diklaim berhasil
(lihat batasan di bawah). Yang dibuktikan secara nyata: aplikasi yang sama
(`review2_app.js`, satu "kode") dijalankan dua kali bersamaan sebagai proses
`node` biasa dengan konfigurasi environment berbeda, lalu satu dihentikan
tanpa mengganggu yang lain, lalu satu proses ketiga dijalankan dari kode
yang sama.

## File latihan Putaran 2

- `review2_app.js` — aplikasi Node.js yang membaca `PESAN` dan `PORT` dari
  environment variable (bukan pesan statis). Default: PESAN="Halo dari
  Container", PORT=3000.
- `review2_Dockerfile` — resep image `halo-app:v1` (node:20-alpine; urutan
  FROM → WORKDIR → COPY review2_package.json → RUN npm install → COPY
  review2_app.js → EXPOSE 3000 → CMD ["node", "review2_app.js"]).
- `review2_package.json` — manifest aplikasi `halo-app`.
- `review2_verifikasi.py` — verifikasi programatik (11/11 lolos, lihat bawah).

## Perintah Docker yang SEHARUSNYA dijalankan (tidak bisa di VM ini)

```bash
docker build -f review2_Dockerfile -t halo-app:v1 .
docker run -d --name app-a -p 3001:3000 -e PESAN="Halo dari Container A" halo-app:v1
docker run -d --name app-b -p 3002:3000 -e PESAN="Halo dari Container B" halo-app:v1
curl http://localhost:3001/   # -> Halo dari Container A
curl http://localhost:3002/   # -> Halo dari Container B
docker stop app-a && docker rm app-a
docker ps                     # app-b masih berjalan
docker images                 # halo-app:v1 masih ada
docker run -d --name app-c -p 3003:3000 -e PESAN="Halo dari Container C" halo-app:v1
```

## Yang benar-benar dijalankan (simulasi proses lokal)

```bash
$ docker --version
/bin/bash: line 1: docker: command not found   (exit 127)

$ node --check review2_app.js   # syntax OK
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

# Dua proses dari KODE yang sama, bersamaan, konfigurasi berbeda:
$ PESAN='Halo dari Container A' PORT=3001 node review2_app.js > /tmp/r2_a.log 2>&1 &
# PID app-a=4507
$ PESAN='Halo dari Container B' PORT=3002 node review2_app.js > /tmp/r2_b.log 2>&1 &
# PID app-b=4508

$ curl -s -i http://localhost:3001/
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8
Halo dari Container A

$ curl -s -i http://localhost:3002/
HTTP/1.1 200 OK
Content-Type: text/plain; charset=utf-8
Halo dari Container B

$ ps -o pid,cmd -p 4507 4508
    PID CMD
   4507 node review2_app.js
   4508 node review2_app.js

# Hentikan HANYA proses pertama (padanan docker stop + docker rm app-a):
$ kill 4507; sleep 1
$ curl -s http://localhost:3002/   # app-b masih merespons
Halo dari Container B               # curl exit 0
$ curl -s --max-time 2 http://localhost:3001/   # app-a sudah mati
                                    # curl exit 7 (Connection refused)

# Proses ketiga dari kode yang sama, port & pesan berbeda (image dipakai ulang):
$ PESAN='Halo dari Container C' PORT=3003 node review2_app.js > /tmp/r2_c.log 2>&1 &
# PID app-c=4537
$ curl -s http://localhost:3003/
Halo dari Container C

# Log ketiga proses:
# Server jalan di port 3001 dengan PESAN="Halo dari Container A"
# Server jalan di port 3002 dengan PESAN="Halo dari Container B"
# Server jalan di port 3003 dengan PESAN="Halo dari Container C"

# Bersih-bersih: kill 4508 4537; curl ke 3002/3003 sesudahnya exit 7 (mati).
```

## Kesimpulan singkat: apa yang membedakan image dan container

- **Image** adalah cetakan yang tidak berubah: satu paket berisi kode +
  dependensi + konfigurasi dasar (di sini diwakili oleh satu file
  `review2_app.js` + `review2_Dockerfile` yang sama untuk semua proses).
  Image tidak "berjalan" dan tidak berubah hanya karena dipakai.
- **Container** adalah image yang sedang berjalan: satu instans hidup dengan
  konfigurasi dan state sendiri. Percobaan ini membuktikannya: kode yang
  sama menghasilkan tiga proses yang menampilkan tiga pesan berbeda
  (A/B/C) hanya karena environment-nya berbeda, dan mematikan satu proses
  tidak memengaruhi proses lain maupun "cetakan"-nya — kode yang sama bisa
  langsung dipakai lagi untuk proses ketiga.
- Analogi: image adalah resep + bahan yang sudah dibungkus; container adalah
  hidangan yang sedang disajikan dari bungkus itu — satu bungkus bisa
  disajikan berkali-kali dengan bumbu (environment) berbeda, dan membuang
  satu piring tidak merusak bungkusnya.

## Batasan — dicatat dengan jujur

- **Docker TIDAK terpasang di VM ini** (`docker: command not found`,
  exit 127). `docker build` (image `halo-app:v1`), `docker run` (container
  `app-a`/`app-b`), `docker ps`, `docker stop`/`rm`, dan `docker images`
  **tidak dijalankan dan tidak diklaim berhasil**. Tidak ada image Docker
  yang berhasil di-build dan tidak ada container Docker yang pernah berjalan
  di sini.
- Yang terverifikasi nyata: (1) isi `review2_Dockerfile` dan
  `review2_app.js` (11/11 pemeriksaan programatik); (2) perilaku
  "satu kode, banyak konfigurasi" lewat tiga proses `node` biasa di port
  3001/3002/3003 dengan pesan berbeda; (3) isolasi proses — mematikan
  proses pertama tidak mengganggu proses kedua.
- **Perbedaan simulasi vs Docker yang sebenarnya:** di simulasi ini tiap
  proses `node` membaca file `review2_app.js` dari disk saat start, jadi
  proses baru akan memakai isi file terbaru; di Docker, container dibuat
  dari image yang sudah dibekukan saat build, sehingga perubahan file lokal
  tidak memengaruhi container baru sampai image di-build ulang. Isolasi
  proses lokal juga lebih lemah daripada container (berbagi filesystem dan
  network host). Jadi simulasi ini membuktikan konsep konfigurasi-nya,
  bukan isolasi container yang sesungguhnya.
- Di simulasi lokal, PORT ikut diubah per proses (3001/3002/3003) karena
  tiap proses memakai port host-nya langsung; di Docker, PORT di dalam
  container tetap 3000 dan yang berbeda adalah pemetaan port host
  (`-p 3001:3000`, `-p 3002:3000`). Perbedaan ini dicatat di komentar
  `review2_Dockerfile`.
