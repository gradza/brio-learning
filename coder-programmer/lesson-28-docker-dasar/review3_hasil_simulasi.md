# Hasil Simulasi — L28 Putaran 3: Satu Image, Banyak Container

**Tanggal:** Sabtu 2026-11-21
**Status:** SIMULASI PROSES LOKAL — Docker tidak terpasang di VM ini, jadi
`docker build/run/ps/logs/rm/images` tidak dijalankan dan tidak diklaim
berhasil (lihat batasan di bawah). Yang dibuktikan secara nyata: aplikasi
yang sama (`review3_app.js`, satu "kode"/image) dijalankan dua kali
bersamaan sebagai proses `node` biasa dengan konfigurasi environment
berbeda, lalu satu dihentikan tanpa mengganggu yang lain, lalu dijalankan
lagi dari kode yang sama tanpa build ulang, plus satu proses ketiga dengan
pesan berbeda.

## File latihan Putaran 3

- `review3_app.js` — aplikasi Node.js yang membaca `APP_MESSAGE` dan `PORT`
  dari environment variable (bukan pesan statis). Default:
  APP_MESSAGE="Halo dari Container", PORT=3000. Putaran 3 memakai
  `APP_MESSAGE` sesuai spesifikasi latihan (Putaran 2 memakai `PESAN`).
- `review3_Dockerfile` — resep image `aplikasi-saya:v1` (node:20-alpine;
  urutan FROM → WORKDIR → COPY review3_package.json → RUN npm install →
  COPY review3_app.js → EXPOSE 3000 → CMD ["node", "review3_app.js"]).
- `review3_package.json` — manifest aplikasi `aplikasi-saya`.
- `review3_dockerignore` — isi `.dockerignore` Putaran 3 (node_modules,
  npm-debug.log, .git, *.md). File `.dockerignore` yang sudah ada di folder
  ini (dari Putaran 1) berisi tiga baris pertama yang sama dan tidak diubah.
- `review3_verifikasi.py` — verifikasi programatik (18/18 lolos, lihat bawah).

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
$ docker ps
/bin/bash: line 14: docker: command not found  (exit 127)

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
$ APP_MESSAGE='Halo dari Container A' PORT=3001 node review3_app.js &   # PID baru, TANPA build ulang
$ curl -s http://localhost:3001/   # -> Halo dari Container A  (HTTP 200)
$ APP_MESSAGE='Halo dari Container C' PORT=3003 node review3_app.js &   # proses ketiga
$ curl -s http://localhost:3003/   # -> Halo dari Container C  (HTTP 200)
# Log: "Server jalan di port 3001 ... A", "Server jalan di port 3001 ... A (lagi)",
#      "Server jalan di port 3003 ... C"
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
  konfigurasi" lewat proses `node` biasa di port 3001/3002/3003.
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
