# L23 — OOP di Python: Class, Object, dan Cara Memodelkan Dunia Nyata

- Track: Python & Data · Level: Pemula · XP: 50
- Sumber: "The best GitHub repos for learning to code in 2026" — https://daily.dev/blog/best-github-repos-for-learning-to-code/

## Ringkasan materi

1. **Class = cetakan, object = hasil nyata.** `class Buku` adalah cetakannya; tiap `Buku(...)` adalah object dengan atribut sendiri (`judul`, `penulis`, `jumlah_halaman`).
2. **`__init__` + `self`.** `__init__` berjalan otomatis saat object dibuat untuk mengisi atribut awal; `self` merujuk ke object itu sendiri, jadi method bekerja pada data object yang memanggilnya.
3. **Method menyatukan data dan perilaku.** `ringkasan()` milik `Buku` memakai atribut object itu sendiri — semua hal tentang buku ada di satu tempat.
4. **Inheritance vs komposisi.** `Buku` bisa mewarisi class lain bila memang "adalah" jenisnya; `Perpustakaan` di sini memakai **komposisi** (memiliki list `Buku`), karena perpustakaan bukan jenis buku.
5. **Enkapsulasi.** Perubahan data dijaga lewat method: `tambah_buku` menolak object bukan-`Buku` (TypeError), jadi aturan tidak bisa dilanggar diam-diam dari luar.

## Latihan

File: `perpustakaan.py`
Perintah: `cd lesson-23-oop-python && python3 perpustakaan.py`

Isi latihan: class `Buku` (atribut `judul`, `penulis`, `jumlah_halaman`; method `ringkasan()`), class `Perpustakaan` (method `tambah_buku`, `cari_berdasarkan_penulis` — pencarian case-insensitive, plus `jumlah_buku` dan `daftar_ringkasan`). Diuji dengan 4 buku nyata: "Laskar Pelangi" (Andrea Hirata, 529), "Bumi Manusia" (Pramoedya Ananta Toer, 535), "Sang Pemimpi" (Andrea Hirata, 292), "Atomic Habits" (James Clear, 320).

Output verifikasi (exit 0):

```
Perpustakaan: Perpustakaan Brio
Jumlah buku: 4
--- Semua buku ---
- "Laskar Pelangi" karya Andrea Hirata — 529 halaman.
- "Bumi Manusia" karya Pramoedya Ananta Toer — 535 halaman.
- "Sang Pemimpi" karya Andrea Hirata — 292 halaman.
- "Atomic Habits" karya James Clear — 320 halaman.
--- Cari penulis "Andrea Hirata" ---
- "Laskar Pelangi" karya Andrea Hirata — 529 halaman.
- "Sang Pemimpi" karya Andrea Hirata — 292 halaman.
Ditemukan: 2 buku
--- Cari penulis "andrea hirata" (huruf kecil) ---
Ditemukan: 2 buku
--- Cari penulis "Tere Liye" (tidak ada) ---
Ditemukan: 0 buku
Validasi OK — TypeError: tambah_buku hanya menerima object Buku
```

Semua perilaku terverifikasi: tambah 4 buku, pencarian mengembalikan 2 buku untuk Andrea Hirata (termasuk saat diketik huruf kecil), 0 buku untuk penulis yang tidak ada, dan validasi tipe menolak input bukan-`Buku`.

## Kuis

**Soal:** Apa peran method `__init__` dalam sebuah class Python?

**Pilihan:**
0. Method yang dijalankan saat program ditutup
1. Method khusus yang dijalankan saat object dibuat untuk mengisi atribut awal
2. Method untuk menghapus object dari memori
3. Method untuk mencetak class ke layar

**Jawaban saya: indeks 1.**

**Penalaran:** `__init__` adalah konstruktor Python — ia dipanggil otomatis tepat setelah object dibuat, dan tugasnya mengisi atribut awal lewat `self` (misalnya `self.judul = judul`). Pilihan 0 salah (penutupan program bukan tugasnya), pilihan 2 salah (penghapusan object ditangani garbage collector/`__del__`, bukan `__init__`), pilihan 3 salah (mencetak adalah tugas `__str__`/`print`). Cross-check dengan `quizAnswer` di JSON: 1 — cocok.

## Putaran 2 (reviewId 45)

File: `review2_keranjang_belanja.py`
Perintah: `cd lesson-23-oop-python && python3 review2_keranjang_belanja.py`

Isi latihan: class `Produk` (atribut `nama`, `harga`, `stok`; `__init__` menolak harga <= 0 dan stok < 0 dengan `ValueError`; method `info()` mengembalikan e.g. `"Kopi - Rp15000 (stok: 10)"`), class `KeranjangBelanja` (menyimpan list pasangan `[produk, jumlah]`; `tambah_produk` menolak jumlah <= 0 dan jumlah > stok, dan hanya mengurangi stok jika penambahan berhasil; `hapus_produk` mengembalikan stok yang dihapus; `hitung_total` menjumlahkan harga * jumlah; `tampilkan_isi` mencetak tiap item beserta total). Diuji dengan 3 produk: Kopi Rp15000/stok 10, Teh Rp8000/stok 5, Gula Rp12000/stok 20.

Output verifikasi (exit 0):

```
Validasi OK (harga 0 ditolak): Harga harus lebih dari 0
Validasi OK (harga negatif ditolak): Harga harus lebih dari 0
Validasi OK (stok negatif ditolak): Stok tidak boleh negatif
Kopi - Rp15000 (stok: 10)
Teh - Rp8000 (stok: 5)
Gula - Rp12000 (stok: 20)
--- Isi Keranjang ---
- Kopi x2 @ Rp15000 = Rp30000
- Teh x3 @ Rp8000 = Rp24000
- Gula x1 @ Rp12000 = Rp12000
TOTAL: Rp66000
Total terhitung: Rp66000 | Total manual: Rp66000 | Cocok: True
DITOLAK: jumlah 5 melebihi stok 'Teh' (2).
DITOLAK: jumlah -1 untuk 'Kopi' tidak valid (harus > 0).
Setelah penolakan: stok teh=2, stok kopi=8, total=Rp66000 (tetap)
Dihapus: Teh x3 — stok dikembalikan ke 5.
--- Isi Keranjang ---
- Kopi x2 @ Rp15000 = Rp30000
- Gula x1 @ Rp12000 = Rp12000
TOTAL: Rp42000
Total setelah hapus Teh: Rp42000 | Total manual: Rp42000 | Cocok: True
SEMUA VERIFIKASI LOLOS: total manual cocok, penolakan tidak mengubah stok/total, hapus mengembalikan stok.
```

Semua perilaku terverifikasi (assert di dalam program, exit 0): total awal Rp66000 cocok dengan hitungan manual (30000+24000+12000); tambah 5 Teh saat stok tinggal 2 dan tambah -1 Kopi keduanya ditolak tanpa mengubah stok maupun total; hapus Teh mengembalikan total ke Rp42000 dan stok Teh kembali ke 5.

### Kuis Putaran 2

**Soal:** Mengapa dalam OOP kita membungkus data (misalnya saldo) dan perilaku yang mengubahnya (misalnya tarik_uang) dalam satu class yang sama, bukan membiarkan kode lain mengubah data itu secara bebas?

**Pilihan:**
0. Agar kode terlihat lebih panjang dan rumit sehingga tampak lebih profesional
1. Agar semua aturan dan validasi berada di satu tempat, sehingga data tetap konsisten dan sulit rusak secara tidak sengaja
2. Agar program Python berjalan lebih cepat secara otomatis tanpa perlu optimasi
3. Agar atribut tersebut tidak bisa lagi dibaca dari luar class sama sekali

**Jawaban saya: indeks 1.**

**Penalaran:** Ini enkapsulasi — aturan perubahan data (misalnya "saldo tidak boleh minus", "tarik hanya boleh sampai batas") ditulis sekali di dalam method class, jadi setiap perubahan lewat jalur yang sama dan tervalidasi. Kalau kode luar bebas mengubah `saldo` langsung, aturan itu bisa dilewati diam-diam dan data rusak tanpa ketahuan. Pilihan 0 salah (tujuan OOP bukan tampil rumit), pilihan 2 salah (membungkus data tidak mempercepat eksekusi), pilihan 3 salah (di Python atribut tetap bisa dibaca dari luar — enkapsulasi di sini soal menjaga perubahan lewat aturan, bukan menyembunyikan total dari pembacaan). Persis yang dipraktikkan di latihan ini: stok produk hanya berubah lewat `tambah_produk`/`hapus_produk` yang memvalidasi dulu.

## Putaran 3 (reviewId 52)

File: `review3_rekening_bank.py`
Perintah: `cd lesson-23-oop-python && python3 review3_rekening_bank.py`

Isi latihan: class `RekeningBank` (atribut `pemilik`, `nomor_rekening`, `saldo` awal 0 dan ditolak jika negatif via `ValueError`, `riwayat_transaksi` list kosong; method `setor` hanya menerima jumlah positif, `tarik` menolak jumlah tidak positif atau melebihi saldo dan mengembalikan `False` jika gagal, `transfer` hanya berhasil jika `tarik` berhasil lalu `setor` ke rekening tujuan, `info()` mengembalikan kalimat berisi pemilik, nomor rekening, dan saldo). Setiap transaksi berhasil dicatat di `riwayat_transaksi` (transfer dicatat sebagai "Transfer ... ke ..." di pengirim dan "Terima transfer ... dari ..." di penerima). Diuji dengan Ani Rp500.000 dan Budi Rp100.000: setor Rp50.000 ke Ani, tarik Rp700.000 dari Ani (ditolak), transfer Rp150.000 Ani → Budi; plus uji tarik Rp0 dan Rp-10.000 (keduanya ditolak).

Output verifikasi (exit 0):

```
Rekening 001-123456 milik Ani — saldo saat ini Rp500.000.
Rekening 002-654321 milik Budi — saldo saat ini Rp100.000.

DITOLAK: tarik Rp700.000 dari Ani — saldo tidak mencukupi (Rp550.000).
DITOLAK: tarik Rp0 dari Ani — jumlah harus positif.
DITOLAK: tarik Rp-10.000 dari Ani — jumlah harus positif.

Rekening 001-123456 milik Ani — saldo saat ini Rp400.000.
Riwayat Ani: ['Setor Rp50.000', 'Transfer Rp150.000 ke Budi']
Rekening 002-654321 milik Budi — saldo saat ini Rp250.000.
Riwayat Budi: ['Terima transfer Rp150.000 dari Ani']

SEMUA VERIFIKASI LOLOS: saldo akhir Ani Rp400.000, Budi Rp250.000; tarik Rp700.000 ditolak tanpa mengubah saldo.
```

Semua perilaku terverifikasi (assert di dalam program, exit 0): saldo akhir Ani Rp400.000 dan Budi Rp250.000 sesuai hitungan (500.000 + 50.000 − 150.000 = 400.000; 100.000 + 150.000 = 250.000); tarik Rp700.000 ditolak dan saldo Ani tetap Rp550.000 sesudahnya; tarik 0/negatif ditolak; riwayat hanya berisi transaksi yang berhasil (penarikan gagal tidak tercatat).

### Kuis Putaran 3

**Soal:** Kamu membuat dua objek dari class RekeningBank yang sama, yaitu rekening Ani dan rekening Budi. Rekening Ani memanggil method tarik() sebesar Rp100.000. Apa yang paling tepat tentang pengaruhnya terhadap rekening Budi?

**Pilihan:**
0. Saldo Budi ikut berkurang Rp100.000 karena kedua objek berbagi atribut saldo yang sama.
1. Saldo Budi tidak berubah karena setiap objek menyimpan atribut saldonya sendiri-sendiri.
2. Method tarik() tidak bisa dipanggil lagi oleh Budi karena method hanya dapat dipakai satu objek.
3. Saldo Budi berubah menjadi sama dengan saldo Ani karena keduanya dibuat dari class yang sama.

**Jawaban saya: indeks 1.**

**Penalaran:** `__init__` mengisi atribut lewat `self` (`self.saldo = saldo`), jadi setiap object menyimpan saldonya sendiri di namespace instance-nya — class hanya cetakan, bukan tempat penyimpanan data bersama. Saat `ani.tarik(100000)` dipanggil, `self` di dalam method merujuk ke object Ani, sehingga hanya `ani.saldo` yang berkurang; `budi.saldo` tidak tersentuh. Ini persis yang dibuktikan latihan Putaran 3: transfer dari Ani hanya mengubah saldo Ani dan Budi lewat jalur masing-masing, bukan karena berbagi saldo. Pilihan 0 salah (atribut instance tidak dibagi antar-object — yang dibagi hanya definisi method di class), pilihan 2 salah (method milik class dan bisa dipanggil object mana pun dari class itu), pilihan 3 salah (dibuat dari class yang sama berarti strukturnya sama, bukan nilainya sama).
