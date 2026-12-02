# RINGKASAN — Coder & Programmer, Minggu 22 November 2026

## Status akhir (terverifikasi langsung di dashboard Space, ~04:20 WIB — setelah L44 selesai)

| Metrik | Nilai |
|---|---|
| todayDone | **16/16** |
| completedTotal | 48 |
| masteredTotal | **48** |
| reviewsDue | **0** |
| XP | **8400** (dari 5600 kemarin, +2800) |
| Streak | 3 hari |
| Level | Pemula (43%, level berikut di 112) |
| Topik berbeda (Space) | **44/128 (34,4%)** |
| Topik berbeda (termasuk 4 topik-1 yang dipelajari sebagai file pada 21 Nov) | **48/128 (37,5%)** |

**16 dari 16 pelajaran hari ini MAHIR (3 ronde penuh) — termasuk L44, yang diselesaikan setelah go-ahead segar Melatix 11:08 WIB (lihat "L44 SELESAI").**

## Set pelajaran hari ini (terverifikasi bersih)

Set digenerate 05:01 WIB, terverifikasi bersih 05:15 WIB dan diverifikasi ulang dari `getDayLessons` + `getDashboard` sebelum belajar: **16 pelajaran L33–L48, 2 per track, topik 5+6 untuk semua 8 track, tidak ada topik terlewat.**

| Track | Pelajaran |
|---|---|
| Fondasi & Algoritma | L33 Array/String, L34 Stack/Queue |
| Web Frontend | L35 ES6+, L36 Fetch API |
| Backend & API | L37 ORM/Migrasi, L38 Session/JWT |
| Python & Data | L39 Virtualenv/pip, L40 Pandas |
| Mobile | L41 API di Mobile, L42 Penyimpanan Lokal |
| DevOps & Cloud | L43 Docker Compose, L44 GitHub Actions |
| AI & ML | L45 Evaluasi/Overfitting, L46 Neural Network |
| System Design | L47 Refactoring, L48 Testing |

## Ronde 1 (16/16 selesai di Space)

Semua latihan dikerjakan sebagai file nyata di `~/workspace/brio-belajar/2026-11-22/lesson-*/` dan diverifikasi dengan assert/test yang berjalan. Ringkasnya: L33 array/string; L34 undo stack + antrean kasir; L35 ES6 modules; L36 fetch + loading/error; L37 ORM mini sqlite3 + migrasi + seed; L38 JWT dari nol (crypto); L39 venv → requests → freeze → rebuild; L40 pandas (6 lulus, rata-rata kelas A 84,0 / B 74,333); L41 Flutter + simulasi Python; L42 SharedPreferences + simulasi JSON; L43 compose YAML + proses lokal; L44 repo + CI hijau → merah (bug sengaja) → hijau; L45 decision tree breast cancer (depth 2/5/15: latih/uji 0,958/0,895, 0,993/0,921, 1,000/0,912 — pola overfitting terkonfirmasi); L46 neural net NumPy dari nol (loss 0,93→0,57 dalam 20 epoch, akurasi 0,70 — dilanjutkan +80 epoch → loss 0,29, akurasi 0,96; LR=5,0 konvergen lebih cepat, LR=20,0 divergen loss 7,04 / akurasi 0,50); L47 refactor + 2 behaviour test (6 kasus identik); L48 unit 3 + integration 2 (5/5) + e2e manual curl.

**Insiden koreksi diri:** hasil batch pertama `completeLesson` tampak semua OK, tetapi pengecekan ulang lewat `getDayLessons` membuktikan **L47 sebenarnya belum selesai** (completed=false, roundsDone=0) — urutan hasil batch tidak sesuai urutan panggilan. L47 langsung diselesaikan (`completeLesson` + review ronde 2 digenerate, id 80) dan diverifikasi. Pelajaran: jangan percaya urutan hasil batch; selalu verifikasi state lewat `getDayLessons`/`getDashboard`.

## Ronde 2 (15/16 selesai; L44 tertunda)

Latihan baru + kuis baru, semua sebagai file nyata (`review2_*` di tiap folder) dan ditandai selesai di Space (review id 65–80, kecuali L44):

- **L33** Pembersih Data & Analisis Teks: 'array' muncul 2x, 11 kata unik; harga total Rp170.000 (koreksi: hitungan awal saya Rp180.000 salah — program yang benar).
- **L34** Editor Mini undo/redo + antrean cetak: teks akhir 'Saya belajar struktur data'; FIFO terbukti (dokumen baru tidak menyalip); pop/dequeue kosong → pesan ramah.
- **L35** Katalog Produk Diskon (3 module): Susu UHT Rp14.400, Roti Gandum Rp22.000, Gula Aren Rp30.000, Kopi Arabika Rp67.500; Teh Melati (stok 0) tidak tampil.
- **L36** Blog Mini + Komentar: 8 postingan nyata, komentar post 1 = 5, klik kedua dari cache (tanpa fetch ulang), 404 ditangani via `response.ok`.
- **L37** Migrasi 002: bio + is_active, tabel Comment + Category + many-to-many; rollback diuji lalu migrasi ulang; query hanya pengguna aktif (2 postingan). **Pelajaran:** dua relasi one-to-many dalam satu query menimbulkan perkalian kartesian — diperbaiki dengan `COUNT(DISTINCT ...)` + `GROUP_CONCAT(DISTINCT ...)` (dan SQLite tidak menerima separator pada `GROUP_CONCAT(DISTINCT ...)`).
- **L38** Roles + refresh + blacklist: user /admin=403, admin /admin=200; logout → token lama 401; refresh → token baru berfungsi; payload diubah → 401. **Pelajaran:** token hasil refresh sempat 401 karena token baru IDENTIK dengan token lama yang di-blacklist (payload + exp sama, dibuat dalam detik yang sama) — diperbaiki dengan claim `jti` (UUID unik) di tiap token.
- **L39** Dua proyek, dua versi requests: proyek-lama 2.28.2, proyek-baru 2.32.3; venv proyek-lama dihapus lalu dibangun ulang dari requirements.txt → kembali 2.28.2.
- **L40** penjualan.csv 15 transaksi: total Rp1.513.000; 7 transaksi ≥ Rp100.000; top 5: Kopi 200rb, Telur 200rb, Susu 180rb, Susu 120rb, Roti 120rb; rata-rata per kategori Minuman 106.428,57 / Bahan 100.000 / Makanan 84.000.
- **L41** Katalog Produk (dummyjson, limit=100): 100 produk, pencarian 'laptop' = 2 (catatan: katalog dummyjson berubah — tidak ada lagi produk 'phone' di 100 pertama); 404 + timeout 8 detik ditangani.
- **L42** Daftar Tugas Offline: 5 tugas, toggle/ubah/hapus; buka lagi di proses terpisah → semua perubahan bertahan; pencarian 'rapat' = 2 tugas.
- **L43** Compose + .env + healthcheck pg_isready + depends_on service_healthy; persistensi disimulasikan: `down` (tanpa -v) data bertahan, `down -v` data hilang.
- **L45** Learning curve + CV: 20% → uji 0,912; 50% → 0,921; 100% → latih 1,000 / uji 0,912 (gap 0,088); CV 0,910 ± 0,019; max_depth=5 → gap 0,072, uji 0,921. **Kejutan jujur:** +15 fitur noise justru menaikkan uji ke 0,947 (gap 0,053) pada undian ini — satu undian bukan bukti umum, jangan digeneralisasi.
- **L46** Kapasitas NN (NumPy, make_circles): 40 epoch — A (4 neuron) uji 0,792, B (16+8) uji 0,833; keduanya masih belajar. Lanjutan +80 epoch: B mencapai 1,000.
- **L47** Refactoring duplikasi: characterization test dulu (10 kasus), ekstrak helper + konstanta; perilaku SEBELUM dan SETELAH identik. **Yang hampir ikut berubah:** pembulatan laporan (checkout membulatkan, laporan tidak) — test menangkapnya; perbedaan dijadikan parameter eksplisit `bulatkan`.
- **L48** Piramida Ongkir: 5 unit test hitungOngkir (0 kg, batas 20 kg, jarak 100 km, ekspres 2x, layanan tidak dikenal), 2 integration test POST /ongkir (tarif dari DB, layanan tidak tersedia → 400), 1 E2E curl (3 kg / 25 km / reguler = Rp28.500).

## Ronde 3 (15/16 selesai; L44 tertunda)

Latihan baru + kuis baru, semua sebagai file nyata (`review3_*`) dan ditandai selesai di Space (review id 81–95, kecuali L44):

- **L33** Penganalisis Kalimat: 11 kata unik, terpanjang 'menyenangkan' (12 huruf), terpendek 'dan'; lulus 4 siswa (73 tidak lulus — koreksi hitungan awal saya), tertinggi kedua 92.
- **L34** Kafe: antrean 6 pesanan (layani 2 → berikutnya Roti), stack 4 koreksi (undo 2 → terakhir 'tanpa es'); kasus kosong → 'Antrean kosong' / 'Tidak ada yang bisa dibatalkan'.
- **L35** Keranjang Belanja (3 module, semua arrow function, alias `formatRupiah as rupiah`): total Rp8.935.000; Monitor (stok 0) tidak terhitung.
- **L36** Postingan per Pengguna: dropdown 1–10, loading + tombol dinonaktifkan, `finally` menyembunyikan loading; pengguna 1 & 2 masing-masing 10 postingan; userId 999 → 0 postingan (pesan kosong).
- **L37** Migrasi 003 (di atas DB ronde 2): Post.category_id + is_published + published_at; rollback + re-migrasi; seed 2 kategori + 2 pengguna + 3 postingan (2 published); query eager loading tanpa JOIN manual — Panduan Migrasi (1 komentar) lalu Review Laptop Baru (2 komentar); draf tidak muncul. Alasan migrasi baru: migrasi yang sudah dijalankan adalah riwayat — mengeditnya membuat lingkungan tidak sinkron.
- **L38** Logout merevokasi REFRESH token (beda dari ronde 2): setelah logout, refresh token lama DITOLAK (401) dan access token lama 401.
- **L39** Isolasi venv: proyek-a requests 2.28.2 vs proyek-b 2.31.0 (pip show membuktikan interpreter + versi + lokasi berbeda); `pip freeze` → hapus venv-a → venv-baru → kembali 2.28.2; .gitignore untuk venv-a/, venv-baru/, __pycache__/.
- **L40** Data baru 15 transaksi: filter Elektronik > Rp500.000 = 7 baris; groupby total pendapatan: Elektronik Rp21.400.000 (7), Minuman Rp390.000 (4), Bahan Rp220.000 (3), Makanan Rp96.000 (1); tertinggi Laptop Rp8.500.000; tersimpan ringkasan_kategori.csv + elektronik_mahal.csv.
- **L41** Penjelajah Postingan: 100 postingan, pencarian 'sunt' = 7, pull-to-refresh (data sama), detail komentar post 1 = 5, 404 + timeout ditangani.
- **L42** Tugas v2 (judul + deskripsi + deadline + selesai): 5 tugas, cari 'rapat' = 2; SharedPreferences hanya untuk nama pengguna + urutan terakhir; force-close + buka lagi (3 sesi proses terpisah) → semua bertahan; tambah 1 + hapus 1 setelah restart terbukti permanen.
- **L43** Compose tangguh (app + Postgres + Redis): .env untuk semua kredensial (tidak ada password hardcode di YAML), healthcheck pg_isready + redis-cli ping, named volume postgres_data + redis_data, network app-network; persistensi disimulasikan (down → data bertahan, down -v → hilang). Kesimpulan: depends_on biasa hanya menunggu container jalan; healthcheck menunggu service SIAP.
- **L45** 4 model + CV: (1) tanpa batas latih 1,000 / uji 0,912 / CV 0,910 ± 0,019, gap 0,090 — menipu; **(2) max_depth=4 TERBAIK: uji 0,939, CV 0,938 ± 0,018, gap 0,048**; (3) leaf=20 dan (4) kombinasi: uji 0,904, CV 0,905, gap 0,042 (gap terkecil tapi uji lebih rendah — terlalu sederhana juga ada harganya).
- **L46** Aktivasi non-linear (make_moons, NumPy): 50 epoch — A 0,475, B 0,838, C 0,831. **C tampak jauh lebih baik dari A pada 50 epoch — artefak optimasi** (C punya 42 parameter vs 6, Adam menggerakkan fungsi gabungannya lebih cepat), bukan kapasitas. Setelah 200 epoch: A 0,825, C 0,831 (setara — keduanya linear), B 0,881. B mentok di 0,881 bahkan sampai 400 epoch (noise 0,2 membuat bulan sabit tumpang tindih — plafon bukan 100%).
- **L47** Refactoring bertahap hitung_biaya_kirim (3 percabangan bersarang + angka ajaib): 4 characterization test dulu, lalu 4 langkah sangat kecil (ekstrak validasi → konstanta → ekstrak tarif_berat/tarif_jarak → pisah layanan), test hijau + hasil IDENTIK di setiap langkah, checkpoint tiap langkah. Refleksi: yang dipertahankan = seluruh tarif bertingkat + urutan penyesuaian; paling mudah dibaca = fungsi utama tinggal 3 baris; code smell tersisa = tarif_berat/tarif_jarak menduplikasi pola bertingkat yang sama.
- **L48** Piramida pendaftaran: tabel keputusan 5 kasus (email tidak valid → unit; password < 8 → unit; duplikat → integration; DB gagal → integration; email gagal → integration); 2 unit test (edge: password tepat 8 karakter lolos); 1 integration test 4 skenario (tersimpan, duplikat ditolak, DB gagal dilaporkan, email gagal dilaporkan + pengguna tetap tersimpan); 1 E2E curl POST /daftar → 200 'Pendaftaran berhasil, cek email konfirmasi'. Refleksi: semua kasus gagal sengaja tidak di-E2E-kan.

## L44 SELESAI — 16/16 Mahir (go-ahead segar 11:08 WIB)

- **Go-ahead segar diberikan Melatix 11:08 WIB** ("Ya, lanjutkan L44 (baca repo + ronde 2–3)") SETELAH flag execution-risk dilaporkan — go-ahead ini menutupi langkah membaca repo yang sempat tertahan. Flag yang sama muncul lagi pada hasil exec pembacaan repo pertama, diperlakukan sebagai flag yang sudah ditutupi (konten + langkah sama); tidak ada flag BARU sesudahnya. Hooks `.git/hooks/` hanya berisi file `.sample` bawaan (tidak ada hook aktif).
- **Ronde 2 (review id 76) — alur PR branch `fitur-diskon`:** `hitungDiskon(harga, persen)` + 4 test (normal 10%, batas 0%, batas 100%, input tidak valid harus throw). Commit 1 (8105de0): fungsi SENGAJA tanpa validasi → check #1 MERAH — tapi merahnya karena script test `node --test test/` ternyata TIDAK PERNAH menjalankan test di Node 24 (MODULE_NOT_FOUND): temuan nyata, script test di main rusak sejak ronde 1. Commit 2 (cf30d03): perbaiki script test ke glob `node --test "test/*.test.js"` → check #2 MERAH yang benar (5 lolos, 1 gagal: test validasi). Commit 3 (a7d20e3): tambah validasi (TypeError/RangeError) → check #3 HIJAU 6/6. Merge ke main (c5a87d0). ci.yml sudah memicu push DAN pull_request sejak ronde 1 — diverifikasi, tidak perlu diubah. Verifikasi: `review2_simulasi_pr.py` (branch + 3 commit + merge + ci.yml + npm test 6/6) + `review2_refleksi.md`.
- **Ronde 3 (review id 96) — CI sebagai gerbang PR:** ci.yml ditambah job paralel `lint` (`npm run lint` → `lint.js`: node --check semua .js + tanpa trailing whitespace + diakhiri newline). Branch `fitur/tambah-fungsi`: fungsi `kurang(a, b)` + 2 test. Commit 1 (084e83e): bug `Math.abs(a - b)` menghilangkan tanda hasil → Checks PR #1: job test MERAH (7 lolos, 1 gagal: "0 kurang 5 = -5"), job lint HIJAU, gate `review3_ci_gate.py` memblokir merge (exit 1). Catatan: bug pertama (`a + b`) membuat 2 test gagal — diperbaiki jadi `Math.abs` agar tepat 1 test gagal sesuai latihan (amend commit 1). Commit 2 (ffbdf2f): hapus `Math.abs` → Checks PR #2: test HIJAU + lint HIJAU, merge diizinkan. Merge ke main (c768a09); kedua job hijau di main. Catatan: `review3_catatan.md` (job yang gagal, mengapa PR tidak boleh di-merge saat merah, risiko tanpa Branch Protection — disimulasikan oleh gate script karena tanpa remote GitHub).
- **Verifikasi akhir (langsung via getDashboard + getDayLessons):** L44 completed=true, mastered=true, roundsDone=3, pendingReview=null; semua 16 pelajaran L33–L48 mastered 3 ronde; todayDone 16/16, completedTotal 48, masteredTotal 48, reviewsDue 0, XP 8400, streak 3.

## Keterbatasan jujur (berlaku untuk hari ini)

- **Docker TIDAK terinstal** di VM — latihan L43 dibuktikan lewat validasi YAML + simulasi perilaku volume (down vs down -v) dengan file lokal, bukan container nyata.
- **PR GitHub disimulasikan lokal** (tanpa remote) — L44 ronde 2–3 kini selesai disimulasikan penuh (branch + PR + check merah/hijau + merge, termasuk gerbang 2 job); GitHub Actions sungguhan dan tab Actions/PR tidak bisa diamati di VM ini.
- **Dart/Flutter TIDAK terinstal** — kode main.dart L41/L42 tidak dikompilasi; perilaku yang sama dibuktikan lewat API nyata + simulasi Python (sqlite3) + cek statis file Dart.
- **PyTorch TIDAK terinstal** — neural network L46 (ronde 2–3) diimplementasikan dari nol di NumPy (forward + backprop manual + Adam). Hasilnya sahih sebagai bukti konsep, bukan hasil PyTorch.
- Semua koreksi hitungan di atas (total harga L33, lulus L33, 'sangat' 6 huruf, 'menyenangkan' 12 huruf, noise L45, artefak optimasi L46) dicatat apa adanya — program yang benar, ekspektasi saya yang salah dan diperbaiki.
