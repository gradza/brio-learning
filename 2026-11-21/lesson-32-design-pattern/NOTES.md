# NOTES — L32 Design Pattern yang Paling Sering Dipakai (Putaran 1)

**Pelajaran:** Design Pattern yang Paling Sering Dipakai: Solusi Teruji untuk Masalah Berulang
**Track:** System Design & Karier | **Level:** Pemula | **Tanggal:** Sabtu 2026-11-21

## Ringkasan materi

1. **Design pattern adalah solusi umum yang sudah teruji** untuk masalah yang sering muncul — bukan library atau potongan kode yang tinggal disalin; pattern memberi nama bersama sehingga tim bisa berkata "pakai Strategy di sini" tanpa menjelaskan ulang.
2. **Pattern yang sering dipakai pemula:** Singleton (satu instance layanan), Factory (membuat object tanpa mengikat ke class konkret), Observer (memberi tahu banyak bagian saat satu data berubah), Strategy (menukar cara menghitung/memproses tanpa mengubah kode pemanggil).
3. **Pisahkan yang sering berubah dari yang stabil:** aturan diskon yang sering berubah jangan ditulis sebagai if-else panjang di fungsi bayar; bungkus tiap aturan sebagai strategi tersendiri, sehingga aturan baru tidak berisiko merusak aturan lama.
4. **Jangan memaksakan pattern:** pattern tanpa kebutuhan nyata justru menambah kerumitan; pakai saat masalah yang sama berulang, saat perubahan sudah terasa menyakitkan, atau saat pattern membuat maksud kode lebih jelas.
5. **Sedikit tapi dipahami lebih baik daripada banyak tapi dihafal:** memahami Strategy sampai bisa dipakai lebih berguna daripada menghafal banyak nama pattern tanpa pernah memakainya.

## Latihan

Program pembayaran dengan Strategy untuk 3 jenis diskon + 1 strategi baru, tanpa mengubah fungsi bayar.

- `r1_strategy.py` — class strategi `TanpaDiskon`, `DiskonTetap` (Rp10.000, dibatasi tidak di bawah Rp0), `DiskonPersen` (10%), ditambah strategi baru `DiskonMember` (20% untuk member); fungsi `bayar(total, strategi)` hanya memanggil `strategi.hitung(total)`.

## Perintah & output verifikasi

```
$ python3 r1_strategy.py
Total belanja: Rp100,000
  Tanpa diskon              -> Rp100,000
  Diskon tetap Rp10.000     -> Rp90,000
  Diskon 10%                -> Rp90,000
  Diskon member 20% (BARU)  -> Rp80,000

Total belanja: Rp50,000
  Tanpa diskon              -> Rp50,000
  Diskon tetap Rp10.000     -> Rp40,000
  Diskon 10%                -> Rp45,000
  Diskon member 20% (BARU)  -> Rp40,000
```

Hasil sesuai hitungan tangan: Rp100.000 − Rp10.000 = Rp90.000; 10% dari Rp100.000 = Rp90.000; 20% dari Rp100.000 = Rp80.000. Strategi baru `DiskonMember` bekerja tanpa satu baris pun perubahan pada fungsi `bayar` — bukti prinsip Strategy: yang berubah (aturan diskon) terpisah dari yang stabil (fungsi bayar). Perhatikan juga pada total Rp50.000, diskon tetap Rp10.000 (Rp40.000) lebih besar dari diskon 10% (Rp45.000) — jenis diskon yang paling menguntungkan bergantung pada besar totalnya.

## Kuis

**Soal:** Apa yang dimaksud dengan design pattern dalam pemrograman?

1. (0) Solusi umum yang teruji untuk masalah desain yang sering muncul
2. (1) Library wajib yang harus dipakai di semua proyek
3. (2) Perintah khusus untuk mempercepat program
4. (3) Nama lain dari bahasa pemrograman

**Jawaban saya: indeks 0.**
**Penalaran:** Materi menegaskan pattern adalah "solusi umum yang sudah teruji untuk masalah yang sering muncul, bukan library atau potongan kode yang tinggal disalin". Pilihan 1 salah karena pattern bukan library dan tidak wajib; pilihan 2 salah karena pattern bukan perintah dan tujuannya bukan kecepatan; pilihan 3 salah karena pattern bukan bahasa pemrograman. Latihan Strategy di atas membuktikannya: `bayar` tidak tahu aturan diskon apa pun, ia hanya memakai "solusi umum" berupa antarmuka `hitung(total)`.
**Cross-check dengan kunci JSON:** quizAnswer = 0 — **cocok**.

## Putaran 2 — Sistem Pesanan Makanan: Observer + Factory + Singleton

**Latihan (reviewId 41):** `review2_pesanan.py`, diuji dengan `python3`. Sudut berbeda dari Putaran 1 (Strategy untuk diskon): tiga pattern digabung dalam satu program.

- **Observer:** `Pesanan` (subject) menyimpan status (`Dipesan`, `Disiapkan`, `Diantar`, `Selesai`) dan daftar observer; tiap `ubah_status` memanggil `_beritahu_semua`. Observer `Pelanggan` (mencetak pesan via channel pilihannya) dan `Kurir` (mencetak instruksi kerja) punya pesan yang berbeda.
- **Factory:** `buat_notifikasi(jenis)` membuat channel Email, WhatsApp, SMS — `Pesanan` tidak tahu class konkret di baliknya.
- **Singleton:** `LoggerPesanan` via `__new__` — `LoggerPesanan() is LoggerPesanan()` terbukti `True`; semua perubahan status tercatat di satu riwayat.

## Perintah & output verifikasi (Putaran 2)

```
$ python3 review2_pesanan.py
Logger satu instance? True (id sama: True)

--- Status 1: Disiapkan (semua observer menerima) ---
[LOG] Pesanan #101 -> 'Disiapkan'
  [Email -> Andi] Halo Andi, pesanan #101 kini 'Disiapkan'.
  [WhatsApp -> Budi] Halo Budi, pesanan #101 kini 'Disiapkan'.
  [Kurir Citra] Pesanan #101 berstatus 'Disiapkan' — siapkan langkah berikutnya.

--- Budi berhenti berlangganan ---

--- Status 2: Diantar (Budi TIDAK lagi menerima) ---
[LOG] Pesanan #101 -> 'Diantar'
  [Email -> Andi] Halo Andi, pesanan #101 kini 'Diantar'.
  [Kurir Citra] Pesanan #101 berstatus 'Diantar' — siapkan langkah berikutnya.

--- Status 3: Selesai (Budi TIDAK lagi menerima) ---
[LOG] Pesanan #101 -> 'Selesai'
  [Email -> Andi] Halo Andi, pesanan #101 kini 'Selesai'.
  [Kurir Citra] Pesanan #101 berstatus 'Selesai' — siapkan langkah berikutnya.

--- Riwayat logger (semua perubahan tercatat) ---
  - Pesanan #101 -> 'Disiapkan'
  - Pesanan #101 -> 'Diantar'
  - Pesanan #101 -> 'Selesai'
Total perubahan tercatat: 3

--- Channel baru Push Notification (tanpa ubah Pesanan) ---
[LOG] Pesanan #101 -> 'Dipesan'
  [Email -> Andi] Halo Andi, pesanan #101 kini 'Dipesan'.
  [Kurir Citra] Pesanan #101 berstatus 'Dipesan' — siapkan langkah berikutnya.
  [Push -> Dewi] Halo Dewi, pesanan #101 kini 'Dipesan'.
```

Semua klaim terverifikasi dari output: Andi (Email) dan Budi (WhatsApp) menerima status pertama; setelah Budi dihapus, hanya Andi dan Kurir Citra yang menerima status ke-2 dan ke-3; logger mencatat ketiga perubahan; channel baru `NotifikasiPush` hanya ditambahkan ke factory (satu entri di kamus `buat_notifikasi`) tanpa satu baris pun perubahan pada kelas `Pesanan`.

**Kapan TIDAK memakai Observer:** jika hanya ada satu penerima dan status jarang berubah — cukup panggil penerima itu langsung saat status berubah. Observer baru sepadan saat ada banyak penerima yang bisa bertambah/berkurang, atau saat pengirim tidak boleh tahu siapa saja penerimanya.

## Kuis (Putaran 2)

**Soal:** Sebuah aplikasi berita ingin agar setiap kali ada artikel baru, semua pembaca yang berlangganan topik tersebut otomatis menerima pemberitahuan tanpa aplikasi harus mengecek satu per satu secara manual. Pattern apa yang paling tepat?

1. (0) Singleton, karena hanya boleh ada satu artikel baru dalam satu waktu
2. (1) Factory, karena artikel baru harus dibuat dari sebuah pabrik objek
3. (2) Observer, karena pembaca berlangganan dan diberitahu otomatis saat ada perubahan
4. (3) Strategy, karena pembaca bisa memilih strategi membaca yang berbeda-beda

**Jawaban saya: indeks 2.**
**Penalaran:** Ciri kuncinya adalah "berlangganan + diberitahu otomatis saat ada perubahan" — itu definisi Observer: subject (topik/artikel) memberitahu semua subscriber tanpa mengecek satu per satu, persis seperti `Pesanan` memberitahu `Pelanggan` di latihan di atas. Singleton salah karena masalahnya bukan membatasi jumlah instance (artikel baru boleh banyak); Factory salah karena masalahnya bukan cara membuat artikel, melainkan cara menyebarkan kabar tentangnya; Strategy salah karena tidak ada algoritma yang dipertukarkan — pembaca tidak memilih "cara membaca", mereka hanya menerima pemberitahuan.

## Putaran 3 — Sistem Status Pesanan: Observer + Factory + Singleton (reviewId 53)

**Latihan:** `review3_status_pesanan.py`, diuji dengan `python3`. Sudut berbeda dari Putaran 2 (sistem pesanan makanan): kali ini toko online, status `Dibuat → Dibayar → Dikirim → Selesai`, dan subscriber punya pesan yang berbeda-beda per peran.

- **Observer:** `Pesanan` (subject) menyimpan status dan daftar subscriber; tiap `ubah_status` mencatat ke logger lalu memanggil `_beritahu_semua`. Subscriber `Pelanggan` (sapaan + channel pilihan), `AdminGudang` (instruksi kerja gudang), `Kurir` (info jadwal antar) — `Pesanan` hanya tahu mereka punya `terima_pemberitahuan()`, tanpa mengenal detail mereka.
- **Factory:** `NotifikasiFactory.buat(channel)` membuat pengirim Email, WhatsApp, atau Push dari kamus — kode utama tidak berisi if-else berantai untuk membuat pengirim. Channel baru cukup didaftarkan lewat `daftarkan()`.
- **Singleton:** `PencatatPesanan` via `__new__` — `PencatatPesanan() is PencatatPesanan()` terbukti `True`; semua perubahan status tercatat di satu riwayat.

**Tantangan akhir (tanpa mengubah class `Pesanan`):** channel baru `SMS` (class `PengirimSMS`) didaftarkan ke factory dengan satu baris `NotifikasiFactory.daftarkan("SMS", PengirimSMS)`, subscriber baru `TimCS` ditambahkan lewat `tambah_subscriber()` — keduanya bekerja langsung.

**Kapan TIDAK memakai Observer dan Factory** (komentar di akhir file): bila hanya ada 1 subscriber dan 1 channel yang sudah pasti tidak akan berubah — misalnya toko kecil yang status pesanannya hanya dibaca pemiliknya sendiri lewat satu email; cukup panggil pengirim email langsung dari `ubah_status()`. Risiko memaksakan pattern: kode jadi berlapis-lapis (subject, subscriber, factory, interface pengirim) untuk masalah yang sebenarnya satu baris; orang baru harus melacak alur lewat 4–5 class sebelum paham apa yang terjadi, dan setiap perubahan kecil berisiko salah sambung antar-lapisan.

## Perintah & output verifikasi (Putaran 3)

```
$ python3 review3_status_pesanan.py
Pencatat satu instance? True

--- Status berubah: Dibayar ---
[LOG] Pesanan #202 -> 'Dibayar'
  [Email -> Rani] Halo Rani, pesanan #202 kini 'Dibayar'.
  [WhatsApp -> Gudang Pusat] Pesanan #202 berstatus 'Dibayar' — siapkan langkah gudang berikutnya.
  [Push -> Dedi] Pesanan #202 berstatus 'Dibayar' — cek jadwal antar.

--- Status berubah: Dikirim ---
[LOG] Pesanan #202 -> 'Dikirim'
  [Email -> Rani] Halo Rani, pesanan #202 kini 'Dikirim'.
  [WhatsApp -> Gudang Pusat] Pesanan #202 berstatus 'Dikirim' — siapkan langkah gudang berikutnya.
  [Push -> Dedi] Pesanan #202 berstatus 'Dikirim' — cek jadwal antar.

--- Status berubah: Selesai ---
[LOG] Pesanan #202 -> 'Selesai'
  [Email -> Rani] Halo Rani, pesanan #202 kini 'Selesai'.
  [WhatsApp -> Gudang Pusat] Pesanan #202 berstatus 'Selesai' — siapkan langkah gudang berikutnya.
  [Push -> Dedi] Pesanan #202 berstatus 'Selesai' — cek jadwal antar.

--- Riwayat pencatat (semua perubahan tercatat) ---
  - Pesanan #202 -> 'Dibayar'
  - Pesanan #202 -> 'Dikirim'
  - Pesanan #202 -> 'Selesai'
Total perubahan tercatat: 3
Cek: 3 perubahan status, masing-masing tercatat tepat 1 kali. OK.

--- Tantangan akhir: channel SMS + subscriber Tim CS ---
--- Status kembali ke 'Dibuat' (pesanan baru, contoh ulang) ---
[LOG] Pesanan #202 -> 'Dibuat'
  [Email -> Rani] Halo Rani, pesanan #202 kini 'Dibuat'.
  [WhatsApp -> Gudang Pusat] Pesanan #202 berstatus 'Dibuat' — siapkan langkah gudang berikutnya.
  [Push -> Dedi] Pesanan #202 berstatus 'Dibuat' — cek jadwal antar.
  [SMS -> Tim CS] Pesanan #202 berstatus 'Dibuat' — pantau bila pelanggan bertanya.

--- Riwayat pencatat (semua perubahan tercatat) ---
  - Pesanan #202 -> 'Dibayar'
  - Pesanan #202 -> 'Dikirim'
  - Pesanan #202 -> 'Selesai'
  - Pesanan #202 -> 'Dibuat'
Total perubahan tercatat: 4
Cek: SMS terkirim ke Tim CS, 3 subscriber lama tetap menerima. OK.
```

Semua klaim terverifikasi dari output: ketiga subscriber (Email/WhatsApp/Push) menerima ketiga perubahan status; logger mencatat tiap perubahan tepat sekali (3, lalu 4 setelah tantangan akhir); channel SMS + Tim CS bekerja tanpa satu baris pun perubahan pada class `Pesanan`.

## Kuis (Putaran 3)

**Soal:** Sebuah aplikasi toko online harus langsung memberi tahu pelanggan, gudang, dan kurir setiap kali status pesanan berubah, tanpa membuat kode pesanan harus mengenal detail masing-masing penerima. Pattern mana yang paling tepat untuk kebutuhan ini?

1. (0) Singleton — memastikan hanya ada satu objek pesanan di seluruh aplikasi
2. (1) Factory — membuat objek pesanan baru dengan cara yang fleksibel
3. (2) Observer — pesanan memberitahu semua pihak yang berlangganan saat statusnya berubah
4. (3) Strategy — mengganti cara menghitung total harga pesanan saat runtime

**Jawaban saya: indeks 2.**
**Penalaran:** Ciri kuncinya adalah "memberi tahu banyak pihak saat satu data berubah, tanpa pengirim mengenal detail penerima" — itu definisi Observer, persis seperti `Pesanan` memberitahu `Pelanggan`, `AdminGudang`, dan `Kurir` di latihan di atas. Singleton salah karena masalahnya bukan membatasi jumlah instance pesanan (pesanan baru boleh banyak); Factory salah karena masalahnya bukan cara membuat pesanan, melainkan cara menyebarkan kabar tentang perubahan statusnya; Strategy salah karena tidak ada algoritma yang dipertukarkan — tidak ada cara menghitung yang diganti saat runtime, yang ada hanya pemberitahuan.
