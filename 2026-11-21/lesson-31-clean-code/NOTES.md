# NOTES — L31 Clean Code (Putaran 1)

**Pelajaran:** Clean Code: Penamaan Jelas dan Fungsi Kecil yang Mudah Dibaca
**Track:** System Design & Karier | **Level:** Pemula | **Tanggal:** Sabtu 2026-11-21

## Ringkasan materi

1. **Kode dibaca jauh lebih sering daripada ditulis** — kejelasan adalah investasi; kode yang membuat pembaca menebak-nebak belum cukup bersih.
2. **Penamaan yang menjelaskan maksud:** fungsi berupa kata kerja (`hitung_total_setelah_diskon`), variabel berupa kata benda (`total_belanja`), boolean berupa pertanyaan (`sudah_lunas`); hindari `a`, `data2`, `f`.
3. **Hindari angka ajaib:** `0.9` yang tersebar di kode diganti konstanta bernama, mis. `FAKTOR_DISKON`, agar artinya jelas dan mudah diubah di satu tempat.
4. **Fungsi kecil, satu tugas:** fungsi panjang yang mengerjakan banyak hal sulit diuji dan menyembunyikan bug; kalau butuh komentar panjang untuk menjelaskan sebuah fungsi, kemungkinan fungsinya perlu dipecah atau namanya diperbaiki.
5. **Konsistensi dan kebersihan:** format sama, urutan bisa ditebak, tidak ada kode mati; baca ulang kode seolah kamu orang baru di proyek itu.

## Latihan

Refactor fungsi hitung total belanja yang berantakan (nama ambigu + angka ajaib) menjadi versi bersih, dengan hasil yang terbukti sama.

- `r1_kotor.py` — SEBELUM: satu fungsi `t(x)` yang sekaligus menghitung subtotal, diskon 10% jika subtotal > Rp100.000, dan PPN 11%.
- `r1_bersih.py` — SESUDAH: konstanta bernama (`AMBANG_DISKON`, `FAKTOR_DISKON`, `TARIF_PPN`) + fungsi kecil satu tugas: `hitung_subtotal`, `hitung_diskon`, `hitung_pajak`, `hitung_total_belanja`.
- `r1_test.py` — tes kesetaraan: membandingkan hasil kotor vs bersih untuk 5 kasus uji (di atas ambang, di bawah ambang, daftar kosong, tepat di ambang Rp100.000, satu barang).

## Perintah & output verifikasi

```
$ python3 r1_kotor.py
Total (versi kotor): Rp 154845.0

$ python3 r1_bersih.py
Subtotal:            Rp 155000
Setelah diskon:      Rp 139500.0
Total (versi bersih): Rp 154845.0

$ python3 r1_test.py
[LOLOS] di atas ambang diskon: kotor=154845.0 bersih=154845.0
[LOLOS] di bawah ambang diskon: kotor=55500.0 bersih=55500.0
[LOLOS] daftar kosong: kotor=0.0 bersih=0.0
[LOLOS] tepat di ambang Rp100.000: kotor=111000.0 bersih=111000.0
[LOLOS] satu barang di atas ambang: kotor=199800.0 bersih=199800.0

5/5 kasus uji lolos — refactor tidak mengubah hasil.
```

Catatan kasus batas: subtotal tepat Rp100.000 TIDAK dapat diskon karena syaratnya `>` (lebih dari), bukan `>=` — perilaku ini sama di kedua versi.

## Kuis

**Soal:** Manakah berikut ini yang paling sesuai dengan prinsip clean code?

1. (0) Menggunakan nama variabel satu huruf agar kode pendek
2. (1) Memberi nama yang jelas, membuat fungsi kecil, dan menghindari angka ajaib
3. (2) Menulis semua logika dalam satu fungsi besar
4. (3) Menambahkan komentar pada setiap baris kode

**Jawaban saya: indeks 1.**
**Penalaran:** Ketiga hal dalam pilihan 1 persis tiga prinsip inti dari materi: nama yang menjelaskan maksud, fungsi kecil satu tugas, dan konstanta bernama pengganti angka ajaib. Pilihan 0 bertentangan langsung dengan prinsip penamaan; pilihan 2 bertentangan dengan prinsip fungsi kecil; pilihan 3 salah karena komentar yang baik menjelaskan *mengapa*, bukan mengulang tiap baris — kode yang jelas seharusnya bisa dibaca tanpa komentar di setiap baris.
**Cross-check dengan kunci JSON:** quizAnswer = 1 — **cocok**.

## Putaran 2 — Refactor Kode Orang Lain

**Latihan (reviewId 42):** refactor kode JavaScript orang lain (bukan kode sendiri) — `review2_refactor.js`, diuji dengan `node`.

Kode asli: satu fungsi `f(d)` dengan nama ambigu (`f`, `d`, `t`, `p`, `q`) dan angka ajaib (`50000`, `0.9`, `5`, `10000`, `200000`, `15000`, `25000`). Artinya setelah dibaca: tiap pesanan berharga > Rp50.000 didiskon 10%, pesanan berjumlah > 5 dipotong Rp10.000, lalu ditambah ongkos kirim Rp15.000 bila total > Rp200.000, kalau tidak Rp25.000. Perilaku ini dipertahankan persis.

Yang diubah:
- Nama ambigu → nama yang menjelaskan maksud: `hitungTotalPesanan`, `daftarPesanan`, `harga`, `jumlah`.
- Dipecah menjadi fungsi kecil satu tugas, masing-masing ≤ 12 baris: `hitungHargaSetelahDiskon`, `hitungPotonganPembelianBanyak`, `hitungTotalSatuPesanan`, `hitungTotalSebelumOngkir`, `hitungOngkosKirim`, `hitungTotalPesanan`.
- Angka ajaib → konstanta bernama: `BATAS_HARGA_DISKON`, `FAKTOR_HARGA_SETELAH_DISKON`, `BATAS_JUMLAH_POTONGAN_BANYAK`, `POTONGAN_PEMBELIAN_BANYAK`, `BATAS_TOTAL_ONGKIR_MURAH`, `ONGKOS_KIRIM_MURAH`, `ONGKOS_KIRIM_MAHAL`.
- Fungsi asli disalin apa adanya sebagai `hitungTotalPesananAsli` hanya untuk pembanding tes.

## Perintah & output verifikasi (Putaran 2)

```
$ node review2_refactor.js
[LOLOS] Pesanan murah (semua harga di bawah batas diskon): asli=75000 refactor=75000
[LOLOS] Pesanan mahal (semua harga di atas batas diskon, total > 200rb): asli=258000 refactor=258000
[LOLOS] Pesanan dalam jumlah banyak (jumlah > 5, potongan berlaku): asli=99000 refactor=99000
3/3 kasus uji lolos — refactor tidak mengubah hasil.
```

Hitungan tangan: murah 30.000 + 20.000 = 50.000 + ongkir 25.000 = 75.000; mahal 150.000×0,9 + 120.000×0,9 = 243.000 + ongkir 15.000 = 258.000; banyak (60.000×0,9 − 10.000) + (40.000 − 10.000) = 74.000 + ongkir 25.000 = 99.000. Semua cocok.

Baca ulang sebagai orang asing: `hitungItem` saya ganti jadi `hitungTotalSatuPesanan` (terlalu samar), dan `ONGKOS_KIRIM_BIASA` saya ganti jadi `ONGKOS_KIRIM_MAHAL` ("biasa" tidak menjelaskan kapan tarif itu dipakai; "mahal" berpasangan jelas dengan "murah"). Tidak ada lagi nama satu huruf di versi refactor.

## Kuis (Putaran 2)

**Soal:** Perhatikan `function p(a, b) { if (a > 100000) return b * 0.9 + 5000; return b + 5000; }` — manakah refactor yang paling sesuai dengan prinsip clean code (penamaan jelas, fungsi kecil satu tugas, konstanta bernama pengganti angka ajaib)?

1. (0) Menambahkan komentar panjang untuk menjelaskan setiap baris, tetapi membiarkan nama fungsi `p`, variabel `a` dan `b`, serta angka `100000`, `0.9`, dan `5000` tetap seperti semula.
2. (1) Menggabungkan semua perhitungan ke dalam satu fungsi yang lebih panjang agar semua logika berada di satu tempat dan mudah diubah.
3. (2) Mengganti nama menjadi `hitungTotalPembayaran(totalBelanja, hargaBarang)`, memecah perhitungan diskon dan ongkos kirim ke fungsi kecil yang masing-masing satu tugas, serta mengganti `100000`, `0.9`, dan `5000` dengan konstanta bernama seperti `BATAS_DISKON`, `FAKTOR_HARGA_SETELAH_DISKON`, dan `ONGKOS_KIRIM`.
4. (3) Mengganti angka ajaib dengan angka lain yang lebih bulat, misalnya `100000` menjadi `200000`, tanpa mengganti nama fungsi dan variabel yang ambigu.

**Jawaban saya: indeks 2.**
**Penalaran:** Hanya pilihan 2 yang menerapkan ketiga prinsip sekaligus — nama yang menjelaskan maksud, fungsi kecil satu tugas, dan konstanta bernama pengganti angka ajaib — persis seperti yang saya lakukan di latihan refactor di atas. Pilihan 0 salah karena komentar tidak menggantikan nama yang jelas (kode yang bersih bisa dibaca tanpa komentar per baris); pilihan 1 bertentangan langsung dengan prinsip fungsi kecil satu tugas; pilihan 3 salah karena angka bulat yang baru tetap angka ajaib — yang diubah hanya nilainya, bukan kejelasannya, dan nama ambigu tetap dibiarkan.

## Putaran 3 — Refactor Fungsi Legacy Checkout (reviewId 54)

**Latihan:** `review3_refactor_checkout.py`, diuji dengan `python3`. Kode legacy orang lain (bukan kode saya): satu fungsi `p(a, b, c)` dengan nama satu huruf dan angka ajaib — dibiarkan apa adanya sebagai `p()` hanya untuk pembanding tes.

**Analisis arti sebenarnya (ditulis di komentar file):**
- `a` = subtotal belanja, `b` = jumlah item, `c` = kota tujuan (`'JKT'` = Jakarta)
- `d` = diskon, `e` = subtotal setelah diskon, `f` = ongkos kirim
- `100000` = batas diskon, `0.1` = tarif diskon 10%, `0.11` = tarif pajak 11%
- `10000` = ongkir Jakarta, `15000` = ongkir luar Jakarta, `25000` = ongkir luar Jakarta bila item > 3
- `200000` = batas gratis ongkir — subtotal setelah diskon di atas ini membuat ongkir Rp0, mengalahkan tarif lain
- Pajak 11% dihitung dari subtotal SETELAH diskon, bukan sebelum.

**Yang diubah:**
- Nama ambigu → nama yang menjelaskan maksud: `subtotal`, `jumlah_item`, `kota_tujuan`, `diskon`, `subtotal_setelah_diskon`, `ongkir`, `pajak`.
- Dipecah menjadi 4 fungsi kecil satu tugas, masing-masing ≤ 8 baris: `hitung_diskon` (5 baris), `hitung_ongkir` (8 baris), `hitung_pajak` (2 baris), `hitung_total_belanja` (6 baris, hanya menggabungkan ketiganya).
- Angka ajaib → konstanta bernama di bagian atas: `BATAS_DISKON`, `TARIF_DISKON`, `TARIF_PAJAK`, `ONGKIR_JAKARTA`, `ONGKIR_LUAR_JAKARTA`, `ONGKIR_BARANG_BANYAK`, `BATAS_BARANG_BANYAK`, `BATAS_GRATIS_ONGKIR`, `KOTA_JAKARTA`.
- Tidak ada lagi variabel satu huruf atau angka ajaib di dalam fungsi refactor.

## Perintah & output verifikasi (Putaran 3)

```
$ python3 review3_refactor_checkout.py
Perincian versi refactor (cek hitungan tangan):
  (a) Rp150.000, 2 item, Jakarta
    diskon Rp15,000 | setelah diskon Rp135,000 | ongkir Rp10,000 | pajak Rp14,850 | TOTAL Rp159,850
  (b) Rp80.000, 5 item, luar Jakarta
    diskon Rp0 | setelah diskon Rp80,000 | ongkir Rp25,000 | pajak Rp8,800 | TOTAL Rp113,800
  (c) Rp250.000, 1 item, Jakarta (gratis ongkir)
    diskon Rp25,000 | setelah diskon Rp225,000 | ongkir Rp0 | pajak Rp24,750 | TOTAL Rp249,750

Tes kesetaraan asli vs refactor:
[LOLOS] (a) Rp150.000, 2 item, Jakarta: asli=159850.0 refactor=159850.0
[LOLOS] (b) Rp80.000, 5 item, luar Jakarta: asli=113800.0 refactor=113800.0
[LOLOS] (c) Rp250.000, 1 item, Jakarta (gratis ongkir): asli=249750.0 refactor=249750.0

3/3 kasus uji lolos — refactor tidak mengubah hasil.
```

Hitungan tangan: (a) 150.000 − 15.000 = 135.000 + 10.000 + 14.850 = 159.850; (b) 80.000 + 25.000 + 8.800 = 113.800 (tanpa diskon karena subtotal ≤ 100.000, ongkir 25.000 karena 5 item > 3); (c) 250.000 − 25.000 = 225.000 + 0 + 24.750 = 249.750 (ongkir gratis karena 225.000 > 200.000). Semua cocok.

## Kuis (Putaran 3)

**Soal:** Perhatikan fungsi berikut: `def hitung(x, y): return x * 0.2 + y * 15000 if x > 50000 else y * 15000` — fungsi ini menggabungkan diskon dan ongkir, memakai nama `x`/`y` dan angka ajaib. Menurut prinsip clean code, perbaikan mana yang paling tepat dan paling berdampak pada keterbacaan?

1. (0) Mengganti nama fungsi menjadi `h()` dan variabel menjadi `a`/`b` agar kodenya lebih ringkas
2. (1) Menambahkan komentar panjang di setiap baris untuk menjelaskan arti `x`, `y`, `0.2`, dan `15000` tanpa mengubah struktur fungsi
3. (2) Memecahnya menjadi `hitung_diskon()` dan `hitung_ongkir()`, mengganti `x`/`y` dengan `subtotal`/`jumlah_item`, serta mengganti `0.2` dan `15000` dengan konstanta bernama seperti `TARIF_DISKON` dan `ONGKIR_PER_ITEM`
4. (3) Menggabungkan semua perhitungan ke dalam satu baris dan menghapus spasi agar fungsi terlihat lebih efisien

**Jawaban saya: indeks 2.**
**Penalaran:** Hanya pilihan 2 yang memperbaiki akar masalahnya: fungsi yang menggabungkan dua tanggung jawab (diskon + ongkir) dipecah menjadi dua fungsi satu tugas, nama `x`/`y` diganti nama yang menjelaskan maksud, dan angka ajaib diganti konstanta bernama — persis tiga prinsip yang saya terapkan di latihan refactor checkout di atas. Pilihan 0 justru memperburuk penamaan (nama satu huruf adalah masalahnya, bukan solusinya); pilihan 1 salah karena komentar tidak menggantikan nama yang jelas dan struktur yang rapi — kode yang bersih seharusnya terbaca tanpa penjelasan per baris; pilihan 3 salah karena menggabungkan semua ke satu baris adalah kebalikan dari fungsi kecil satu tugas, dan "efisien" di sini hanya soal tampilan, bukan keterbacaan.
