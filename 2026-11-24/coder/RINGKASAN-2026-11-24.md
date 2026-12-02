# RINGKASAN — Coder & Programmer Day-5, Selasa 24 November 2026

**Status: 16/16 pelajaran MAHIR (3 ronde penuh, file nyata, semua PASS).**
Workdir: `~/workspace/brio-belajar/2026-11-24/coder/` — 124 file, 16 subfolder per pelajaran.
Setiap pelajaran: ronde 1 = materi + latihan + kuis Space; ronde 2 & 3 = latihan BARU + kuis BARU (dibuat sendiri, diverifikasi eksekusi nyata).

## Lingkungan (dicek di awal)
- Tersedia: Python 3.12.3, Node v24.22.1, sqlite3 3.45.1, Pillow, numpy, internet (jsonplaceholder terjangkau).
- TIDAK terinstal: docker, kotlinc, swift, PyTorch, sklearn, psql, tsc, redis-server, nginx, kubectl.
- Kabar baik: Pillow + numpy TERNYATA tersedia — L77 memakai Pillow nyata, tanpa substitusi PPM.

## Substitusi (jujur, dicatat per pelajaran)
| Pelajaran | Substitusi |
|---|---|
| L69 Redis | redis-server tidak ada → cache-aside in-memory Node Map + TTL (perilaku set/get/expire sama) |
| L67/L68 React | JSX ditulis lengkap; logika diuji di Node (tanpa bundler/emulator); L68 fetch NYATA jsonplaceholder |
| L73/L74 React Native/Expo | Expo Go/emulator tidak ada → komponen ditulis lengkap + logika diuji di Node; L74 timer 10 dtk NYATA |
| L75 VPS | Tanpa VPS sungguhan → Node lokal + PM2 ecosystem.config.js + nginx.conf (divalidasi struktur, bukan `nginx -t`) |
| L76 Kubernetes | Minikube/kubectl tidak ada → YAML ditulis + divalidasi parse + simulasi controller Deployment Python |
| L78 LLM | Tanpa LLM lokal → simulator prediksi token n-gram (bigram) + sampling temperature di Python |

## Per pelajaran (3 ronde, semua PASS)
- **L65 Sorting & Searching** — R1: 20 angka acak, sorted(), binary+linear cari 42 (tidak ada: linear 20 vs binary 5 banding). R2: target awal/akhir/tengah/tidak ada/kosong; binary worst-case ≤5. R3: string + n=1000 (binary 10 vs linear 1000 banding). Kuis Space BENAR.
- **L66 Big-O** — R1: O(1)/O(n²)/O(n), n=100/1000/10000 (O(n²) 5,18 dtk di n=10.000). R2: O(log n) & O(n log n) — KOREKSI: versi pertama ikut mengukur `list(range(n))` sehingga tampak linear; diperbaiki (list di luar timer): binary ~1,5µs (n=1.000) → ~2,6µs (n=1.000.000). R3: O(n) vs O(n²) hasil identik. Kuis Space BENAR (O(n²)).
- **L67 React State & Hooks** — R1: DaftarBelanja.jsx (useState tambah/hapus/tandai + useEffect hitung belum dibeli; logika Node PASS). R2: filter + edit nama. R3: persistensi (simulasi localStorage via file) + progres 33%. Kuis Space BENAR.
- **L68 Routing & Data Fetching** — R1: App.jsx 2 halaman React Router + fetch NYATA jsonplaceholder (10 pengguna; detail id 3 = Clementine Bauch). R2: routing 404 + pencarian + id 999 → `{}`. R3: nested route /pengguna/:id/posts (10 posts). Kuis Space BENAR (useParams).
- **L69 Caching Redis** — R1: server Node /produk/:id — panggilan 1=DB, 2=cache, 3 (setelah TTL 5,2 dtk)=DB. R2: invalidasi cache saat update (anti-stale). R3: cache 0,034ms vs DB 50,6ms (~1469x). Kuis Space BENAR (TTL). Substitusi: Map+TTL.
- **L70 API Design & Versioning** — R1: API perpustakaan v1 + server nyata: pinjam → 201, pinjam ulang → 409, pagination page=2/limit=2 → total_pages 3, GET /v1/buku/5 → 200. R2: versioning + 404. R3: rate limit 3/menit + idempotency key. Kuis Space BENAR (GET /v1/buku/5).
- **L71 SQL Analisis Data** — R1: SQLite toko.db (10 produk, 22 penjualan): kategori tertinggi Minuman Rp2.190.000; 5 terlaris (Air Mineral 43). R2: HAVING, tren harian, subquery. R3: RANK window + pangsa (Minuman 50,2%). Kuis Space BENAR (GROUP BY).
- **L72 Statistik Dasar** — R1: 30 waktu muat + outlier 15 dtk: mean 1,383→1,823, median tetap 1,300, std 0,403→2,477 + kesimpulan 4 kalimat. R2: p50/p90/p95 + IQR deteksi tepat [15.0]. R3: versi A vs B (43,8% lebih cepat, max(B)<min(A)). Kuis Space BENAR (Median).
- **L73 React Native** — R1: ProfilScreen.jsx (View + StyleSheet + tombol Ikuti 120→121). R2: like per post (total 42). R3: stack navigasi 2 layar. Kuis Space BENAR (View). Substitusi: logika diuji di Node.
- **L74 Notifikasi & Background Task** — R1: PengingatScreen.jsx + alur izin (ditolak/diberikan) + local notification timer NYATA 10.002ms. R2: 3 pengingat, 1 dibatalkan (a,c terkirim). R3: batasan OS background task. Kuis Space BENAR. Substitusi: alur diuji di Node.
- **L75 Deployment VPS** — R1: app.js Hello World 200 + nginx.conf (listen 80 → proxy_pass 3000) + PM2 config. R2: simulasi PM2 restart otomatis 2x saat crash. R3: checklist deploy + health check 200 + tanpa .env bocor. Kuis Space BENAR. Substitusi: Node lokal + file Nginx.
- **L76 Kubernetes** — R1: deployment.yaml 3 replika nginx tervalidasi + simulasi hapus 1 Pod → pengganti otomatis + kesimpulan 3 kalimat. R2: service.yaml + scale 3→5→2→3 + rolling update 1.25→1.26. R3: Deployment vs StatefulSet vs DaemonSet + label selector. Kuis Space BENAR (Pod). Substitusi: simulasi Python.
- **L77 Computer Vision** — R1: Pillow NYATA: foto 200×120 → grayscale (rata-rata 130,1) → 100×60 → threshold 128 (49,5% putih) + 3 kalimat info hilang. R2: threshold 64/128/192 + deteksi tepi (137 piksel kuat). R3: histogram + rotasi 90° + rotasi 4×90° kembali identik. Kuis Space BENAR (matriks piksel RGB).
- **L78 LLM** — R1: simulator bigram, prompt sama 3 temperature (rendah deterministik 1 hasil; sedang/tinggi 3 hasil berbeda). R2: 3 cara penulisan prompt. R3: tokenisasi + top-k + top-p. Kuis Space BENAR (token berikutnya). Substitusi: simulator n-gram.
- **L79 URL Shortener** — R1: desain (fungsional/non-fungsional, skema urls, API) + base62 5 angka + 1000 ID → 1000 kode unik. R2: server SQLite nyata: POST → 201 kode, GET → 302 + klik tercatat. R3: 62^6 ≈ 56,8 miliar; kode acak 4 karakter: 5 bentrok dari 10.000. Kuis Space BENAR (base62 dari ID).
- **L80 Feed & Timeline** — R1: fan-out on write 5 pengguna, citra posting 3x, timeline ani/dewi/budi = 3, eko = 0 + 3 kalimat soal 1 juta follower. R2: fan-out on read + urutan kronologis. R3: pagination cursor 25 postingan + biaya fan-out. Kuis Space BENAR.

## Pelajaran yang TIDAK mencapai Mahir
**Tidak ada.** 16/16 Mahir. Dua cacat kecil ditemukan & diperbaiki selama kerja (bukan kegagalan):
1. L66 ronde 2: timer ikut mengukur konstruksi list → dikoreksi, hasil akhir O(log n) terbukti.
2. L71 ronde 3: indeks kolom salah (IndexError) → diperbaiki, pangsa total 99,9% (~100%).

## Kuis Space (16/16 jawaban benar, terverifikasi eksekusi)
L65 buang separuh data | L66 O(n²) | L67 useState simpan data + render ulang | L68 useParams | L69 TTL | L70 GET /v1/buku/5 | L71 GROUP BY | L72 Median | L73 View | L74 hemat baterai | L75 Nginx teruskan ke port lokal | L76 Pod unit terkecil | L77 matriks piksel RGB | L78 token berikutnya | L79 base62 dari ID | L80 fan-out on write.

## Catatan koordinator
- Penandaan Space (completeLesson + review ronde 2/3) dilakukan koordinator seperti Day-4; semua bukti ada di file `kuis-ronde*.md` + output eksekusi per pelajaran di atas.
- Satu-satunya keterbatasan nyata: tidak ada emulator/Expo Go, Redis, Nginx, Minikube, VPS, dan LLM lokal di VM — semua diganti substitusi yang diizinkan dan dicatat di atas; TIDAK ada klaim tool yang tidak dipakai.
