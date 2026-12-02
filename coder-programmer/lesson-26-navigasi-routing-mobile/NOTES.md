# L26 — Navigasi dan Routing Mobile (Putaran 1)

- **Judul:** Navigasi dan Routing Mobile: Pindah Halaman dan Mengirim Data antar Layar
- **Track:** Mobile · **Level:** Pemula · **XP:** 50
- **Tanggal:** Sabtu 2026-11-21

## Ringkasan materi

1. **Navigasi = tumpukan (stack) layar** — `Navigator.push` menaruh layar baru di atas tumpukan, `Navigator.pop` mengambil layar teratas sehingga pengguna kembali ke layar sebelumnya. Model tumpukan ini menentukan perilaku tombol kembali.
2. **Mengirim data antar layar** — lewat konstruktor halaman tujuan (mis. `HalamanDetail(nama: "Buku")`) atau lewat `arguments` pada named route. Named route memusatkan daftar halaman; konstruktor lebih jelas dan aman secara tipe untuk data kompleks.
3. **Pola navigasi digabung sesuai kebutuhan** — `BottomNavigationBar` untuk bagian utama, `Navigator` untuk halaman detail, dialog untuk konfirmasi singkat tanpa pindah halaman.
4. **Jaga alur kembali tetap jelas** — jangan buat tumpukan terlalu dalam tanpa jalan kembali, dan pastikan pengguna selalu tahu posisinya di aplikasi.
5. **State saat kembali** — data yang seharusnya tetap ada (mis. isi keranjang) jangan sampai hilang hanya karena halaman dibangun ulang; karena itu keranjang disimpan di widget induk (Beranda), bukan di halaman Detail.

## Latihan (Putaran 1)

- **File Dart:** `r1_navigasi.dart` — aplikasi toko lengkap dengan 3 halaman:
  - **Beranda:** daftar 3 produk (Buku Python Rp75.000, Buku Flutter Rp89.000, Tas Laptop Rp250.000). Ketuk produk → `Navigator.push` ke Detail dengan produk dikirim lewat konstruktor. Ikon keranjang di AppBar → `Navigator.push` ke Keranjang.
  - **Detail:** menampilkan nama + harga produk yang diterima lewat konstruktor. Tombol "Tambah ke Keranjang" memanggil callback ke Beranda lalu `Navigator.pop` kembali. Ada tombol "Kembali" eksplisit.
  - **Keranjang:** menampilkan isi keranjang + total harga, tiap item bisa dihapus, tombol kembali memakai `Navigator.pop`.
  - Keranjang disimpan sebagai state di Beranda (induk) agar tidak hilang saat kembali dari Detail.
- **File simulasi:** `r1_navigasi_sim.py` — simulasi Python dari logika yang sama (tumpukan push/pop + pengiriman data lewat konstruktor + keranjang di induk).

## Hasil simulasi (dijalankan nyata dengan `python3`)

Semua 7 skenario LULUS:

| Skenario | Hasil |
|---|---|
| S1 awal | tumpukan [Beranda] |
| S2 push Detail "Buku Flutter" | data diterima lengkap (nama + Rp89.000) |
| S3 tambah ke keranjang + pop | kembali ke Beranda, keranjang = [Buku Flutter] |
| S4 buka Detail "Tas Laptop", pop tanpa beli | keranjang tetap [Buku Flutter] |
| S5 tambah "Buku Python", buka Keranjang | 2 item, total Rp164.000 |
| S6 pop dari Keranjang ke Beranda; pop di akar | ditolak, tumpukan tetap [Beranda] |
| S7 alur buka–kembali berulang | tumpukan kembali bersih [Beranda] |

Output akhir: `SEMUA SIMULASI L26 LULUS.` Keranjang akhir: ['Buku Flutter', 'Buku Python'] (total Rp164.000).

**Catatan perbaikan selama kerja:** simulasi sempat gagal di S5 dengan `AttributeError: 'list' object has no attribute 'nama'` karena `__repr__` Halaman mengasumsikan data selalu berupa Produk, padahal Keranjang menerima list. Diperbaiki dengan menangani data list secara eksplisit, lalu dijalankan ulang dan lulus semua. Ini bug simulasi Python, bukan bug logika navigasi.

## Batasan — dibaca dengan jujur

**Flutter/Dart TIDAK terpasang di VM ini** (`flutter: command not found`, `dart: command not found`, dicek 2026-11-21). Karena itu kode Dart di `r1_navigasi.dart` ditulis lengkap dan rapi seolah akan dikompilasi, tetapi **tidak bisa dikompilasi/dijalankan di sini**. Yang dijalankan dan diverifikasi secara nyata adalah **simulasi logika Python** di atas — perilaku tumpukan navigasi dan pengiriman datanya sama, tetapi bukan eksekusi Flutter.

## Kuis

**Soal:** Method Flutter yang digunakan untuk membuka halaman baru di atas tumpukan navigasi adalah:

**Pilihan:**
0. Navigator.push
1. Navigator.delete
2. Navigator.closeAll
3. Navigator.hide

**Jawaban saya: indeks 0.**

**Penalaran (sebelum cross-check):** Materi dan `codeExample` pelajaran ini memakai `Navigator.push(context, MaterialPageRoute(...))` untuk menaruh halaman baru di atas tumpukan, dan `Navigator.pop` untuk kembali. Tiga pilihan lain bukan method Navigator yang nyata — tidak ada `Navigator.delete`, `Navigator.closeAll`, atau `Navigator.hide` untuk membuka halaman.

**Cross-check dengan kunci di JSON:** `quizAnswer = 0` — **cocok** dengan jawaban saya.

---

## Putaran 2 (reviewId 46)

### Latihan baru — "Pesan Tiket Wisata"

- **File Dart:** `review2_tiket_wisata.dart` — aplikasi lengkap dengan 3 halaman memakai **named routes** yang didaftarkan di `MaterialApp` (`/`, `/detail`, `/konfirmasi`), tanpa konstruktor langsung:
  - **Beranda (`/`):** daftar 4 destinasi (Pantai Kuta Rp50.000, Candi Borobudur Rp75.000, Kawah Bromo Rp100.000, Raja Ampat Rp250.000), masing-masing nama + lokasi + harga tiket. Ketuk destinasi → `Navigator.pushNamed(context, '/detail', arguments: destinasi)`.
  - **Detail (`/detail`):** membaca data via `ModalRoute.of(context)!.settings.arguments as Destinasi`; pemilih jumlah tiket (+/-) dengan batas minimum 1; total harga = harga × jumlah, tampil langsung; tombol "Pesan Sekarang" → `pushNamed('/konfirmasi', arguments: Pesanan(...))`.
  - **Konfirmasi (`/konfirmasi`):** membaca `Pesanan` via `arguments`; tampilkan ringkasan (nama destinasi, jumlah tiket, total harga); tombol "Selesai" → `Navigator.pushNamedAndRemoveUntil(context, '/', (route) => false)` sehingga pengguna tidak bisa kembali ke Konfirmasi atau Detail dengan tombol back.
- **File simulasi:** `review2_tiket_wisata_sim.py` — simulasi Python dari logika yang sama (tumpukan Navigator + `pushNamed`/`pushNamedAndRemoveUntil`/`pop` + `arguments`).

### Hasil simulasi (dijalankan nyata dengan `python3`)

Semua 9 skenario LULUS:

| Skenario | Hasil |
|---|---|
| S1 awal | tumpukan [Beranda], 4 destinasi |
| S2 klik Kawah Bromo | Detail terima arguments lengkap (nama, lokasi, Rp100.000) |
| S3 jumlah tiket 3 | total Rp300.000 |
| S4 kurang sampai 1 | tidak bisa di bawah 1, total Rp100.000 |
| S5 pesan 2 tiket | Konfirmasi terima Pesanan lengkap (Bromo, 2 tiket, Rp200.000) |
| S6 tombol "Selesai" | tumpukan hanya [Beranda], Detail + Konfirmasi terhapus |
| S7 back di Beranda | ditolak, tumpukan tetap [Beranda] |
| S8 alur penuh Raja Ampat 4 tiket | total Rp1.000.000, lalu Selesai → [Beranda] |
| S9 route tak terdaftar | ditolak (routes harus didaftarkan di MaterialApp) |

Output akhir: `SEMUA SIMULASI L26 PUTARAN 2 LULUS.` Tumpukan akhir: `/`.

### Kuis baru (Putaran 2)

**Soal:** Setelah login berhasil, pengguna masuk ke Beranda dan tidak boleh bisa kembali ke halaman Login dengan tombol back. Cara navigasi manakah yang paling tepat digunakan?

**Pilihan:**
0. Navigator.push ke Beranda agar halaman Login tetap tersimpan di bawahnya
1. Navigator.pushReplacement ke Beranda agar halaman Login diganti dan tidak bisa dikembalikan
2. Navigator.pop dari halaman Login, lalu membuka Beranda tanpa mengganti tumpukan
3. Membiarkan halaman Login tetap terbuka dan menumpuk Beranda di atasnya

**Jawaban saya: indeks 1.**

**Penalaran (penalaran saya sendiri):** `pushReplacement` mengganti halaman teratas (Login) dengan Beranda, jadi Login tidak lagi ada di tumpukan dan tombol back tidak bisa kembali ke sana — tepat sesuai syarat soal. Pilihan 0 salah: `push` justru menyimpan Login di bawah Beranda, sehingga back akan kembali ke Login. Pilihan 3 sama saja dengan `push` — Login tetap di tumpukan. Pilihan 2 tidak masuk akal: `pop` dari Login akan menutup Login dan kembali ke halaman sebelumnya (bukan membuka Beranda), dan "membuka Beranda tanpa mengganti tumpukan" justru bertentangan dengan tujuan menghilangkan Login.

**Catatan:** kunci jawaban kuis Putaran 2 ini tidak ada di `lessons-2026-11-21.json` (tidak ditemukan `reviewId` 46 di sana), jadi tidak ada cross-check — jawaban di atas murni dari penalaran saya.

### Batasan — dibaca dengan jujur (Putaran 2)

Sama seperti Putaran 1: **Flutter/Dart TIDAK terpasang di VM ini** (`flutter`/`dart` tidak ditemukan, dicek lagi 2026-11-21). Kode Dart di `review2_tiket_wisata.dart` ditulis lengkap dan rapi seolah akan dikompilasi, tetapi **tidak bisa dikompilasi/dijalankan di sini**. Yang dijalankan dan diverifikasi secara nyata adalah **simulasi logika Python** di atas.

---

## Putaran 3 (reviewId 59)

### Latihan baru — "Pesan Makanan"

- **File Dart:** `review3_pesan_makanan.dart` — aplikasi lengkap dengan 3 halaman memakai **named routes** yang didaftarkan di `MaterialApp` (`/` Beranda, `/detail` Detail, `/checkout` Checkout):
  - **Beranda (`/`):** daftar 3 menu (Nasi Goreng Rp20.000, Mie Ayam Rp15.000, Es Teh Manis Rp5.000). Ketuk menu → `Navigator.pushNamed(context, '/detail', arguments: menu)` mengirim **objek Menu lengkap** (nama + harga). Hasil ditangkap dengan `await Navigator.pushNamed`; bila hasil tidak null, ditambahkan ke daftar pesanan di dalam `setState` dan SnackBar konfirmasi ditampilkan. Total pesanan dihitung dari daftar dan tampil di atas. Tombol "Lihat Pesanan" (nonaktif bila pesanan kosong) → `Navigator.pushNamed(context, '/checkout', arguments: _pesanan)`.
  - **Detail (`/detail`):** membaca Menu via `ModalRoute.of(context)!.settings.arguments as Menu`; pemilih jumlah (+/-) dengan batas minimum 1; total = harga × jumlah tampil langsung; tombol "Tambah ke Pesanan" → `Navigator.pop(context, {'nama': ..., 'jumlah': ..., 'total': ...})`. Menekan kembali tanpa memesan mengembalikan **null** — Beranda menanganinya (pesanan tidak bertambah, tanpa error).
  - **Checkout (`/checkout`):** membaca daftar pesanan via `arguments`; tampilkan ringkasan tiap item + total harga; tombol "Selesai" → `Navigator.pushNamedAndRemoveUntil(context, '/', (route) => false)` sehingga pengguna tidak bisa kembali ke Checkout.
- **File simulasi:** `review3_pesan_makanan_sim.py` — simulasi Python dari logika yang sama (tumpukan Navigator + `pushNamed`/`pop(result)`/`pushNamedAndRemoveUntil` + `arguments`; `pop(None)` meniru tombol kembali tanpa memesan).

### Hasil simulasi (dijalankan nyata dengan `python3`)

Semua 11 skenario LULUS:

| Skenario | Hasil |
|---|---|
| S1 awal | tumpukan [Beranda], 3 menu, pesanan kosong |
| S2 klik Nasi Goreng | Detail terima objek Menu lengkap (nama + Rp20.000) |
| S3 jumlah 3 | total Rp60.000 |
| S4 kurang sampai 1 | tidak bisa di bawah 1, total Rp20.000 |
| S5 jumlah 2 + "Tambah ke Pesanan" | pop kembalikan dict lengkap, pesanan +Nasi Goreng x2 Rp40.000, SnackBar tampil |
| S6 back tanpa memesan (hasil null) | pesanan tetap 1 item, tanpa error, SnackBar tidak berubah |
| S7 Es Teh Manis x3 | pesanan 2 item, total Rp55.000 |
| S8 "Lihat Pesanan" | Checkout terima daftar pesanan, ringkasan benar, total Rp55.000 |
| S9 tombol "Selesai" | tumpukan hanya [Beranda], back ditolak, pesanan selesai (Beranda baru kosong) |
| S10 route tak terdaftar | ditolak (routes harus didaftarkan di MaterialApp) |
| S11 alur penuh Mie Ayam x1 | total Rp15.000, lalu Selesai → [Beranda] |

Output akhir: `SEMUA SIMULASI L26 PUTARAN 3 LULUS.` Tumpukan akhir: `/`.

### Kuis baru (Putaran 3)

**Soal:** Kamu membuka halaman Edit Profil dari Beranda dan perlu mengirim nama baru yang disimpan pengguna kembali ke Beranda. Bagaimana cara yang tepat untuk melakukannya di Flutter?

**Pilihan:**
0. Memanggil Navigator.push lagi dari halaman Edit Profil untuk membuka Beranda baru di atas tumpukan navigasi
1. Memanggil Navigator.pop(context, namaBaru) di halaman Edit Profil, lalu menangkap hasilnya di Beranda dengan await pada Navigator.push
2. Memanggil Navigator.pushReplacement di Beranda tanpa mengirim data apa pun
3. Menyimpan nama baru di variabel global, lalu menutup dan membuka ulang aplikasi

**Jawaban saya: indeks 1.**

**Penalaran (penalaran saya sendiri):** `Navigator.pop` menerima argumen kedua berupa hasil, dan `Navigator.push` mengembalikan `Future` yang selesai dengan hasil itu — jadi `await` pada `push` di Beranda adalah mekanisme resmi Flutter untuk "mengembalikan data" dari halaman yang ditutup. Pilihan 0 salah: `push` lagi justru menumpuk Beranda baru di atas Edit Profil (ada dua Beranda, dan Edit Profil tetap di bawahnya) — bukan kembali dengan data. Pilihan 2 salah: `pushReplacement` memang mengganti halaman, tetapi tanpa mengirim data dan dipanggil dari tempat yang salah (bukan dari Edit Profil saat menyimpan). Pilihan 3 salah: variabel global rapuh dan sulit dilacak, dan menutup-membuka ulang aplikasi bukan cara mengirim data antarhalaman — pengguna juga kehilangan posisi navigasinya.

**Catatan:** kunci jawaban kuis Putaran 3 ini tidak ada di `lessons-2026-11-21.json` (tidak ditemukan `reviewId` 59 di sana), jadi tidak ada cross-check — jawaban di atas murni dari penalaran saya.

### Batasan — dibaca dengan jujur (Putaran 3)

Sama seperti Putaran 1 dan 2: **Flutter/Dart TIDAK terpasang di VM ini** (`which flutter dart` tidak menemukan keduanya, dicek lagi 2026-11-21). Kode Dart di `review3_pesan_makanan.dart` ditulis lengkap dan rapi seolah akan dikompilasi, tetapi **tidak bisa dikompilasi/dijalankan di sini**. Yang dijalankan dan diverifikasi secara nyata adalah **simulasi logika Python** di atas.
