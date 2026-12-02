# L25 — State Management di Flutter (Putaran 1)

- **Judul:** State Management di Flutter: Mengelola Data agar UI Selalu Sinkron
- **Track:** Mobile · **Level:** Pemula · **XP:** 50
- **Tanggal:** Sabtu 2026-11-21

## Ringkasan materi

1. **State adalah data yang bisa berubah dan memengaruhi tampilan** — contohnya angka penghitung, isi keranjang, atau status login. Kalau state berubah, tampilan harus ikut berubah.
2. **StatelessWidget vs StatefulWidget** — StatelessWidget tampilannya tetap; StatefulWidget punya state internal dan bisa membangun ulang tampilannya saat state berubah.
3. **`setState` adalah cara dasar mengubah state** — ubah variabel di dalam `setState`, lalu Flutter memanggil `build` lagi dan memperbarui layar. Mengubah state di luar `setState` tidak akan terlihat di layar karena Flutter tidak tahu tampilan perlu diperbarui.
4. **Letakkan state di tempat yang tepat** — state yang hanya dipakai satu widget disimpan di widget itu; state yang dipakai banyak widget dinaikkan ke widget induk dan diteruskan lewat parameter, atau memakai Provider. Bedakan state sementara (mis. tab aktif) dari state aplikasi (mis. data pengguna).
5. **Jangan berlebihan** — terlalu banyak state global membuat perubahan kecil memicu pembangunan ulang yang besar; terlalu dalam membuat state sulit dibagikan. Mulai dari `setState` sederhana, pindah ke Provider/Riverpod saat terasa sempit.

## Latihan (Putaran 1)

- **File Dart:** `r1_penghitung.dart` — aplikasi lengkap: `StatefulWidget` penghitung (Tambah / Kurang / Reset) + daftar favorit (tombol "Tambah ke Favorit" menyimpan angka saat itu; tiap item favorit bisa dihapus). Semua perubahan tampilan memakai `setState`. Tambahan dari materi: favorit tidak menyimpan duplikat, dan penghitung tidak bisa turun di bawah 0.
- **File simulasi:** `r1_penghitung_sim.py` — simulasi Python dari logika yang sama (state penghitung + tambah/hapus favorit, dengan `set_state` yang meniru `setState` + `build` ulang).

## Hasil simulasi (dijalankan nyata dengan `python3`)

Semua 7 skenario LULUS:

| Skenario | Hasil |
|---|---|
| S1 tambah 3x | hitung = 3 |
| S2 simpan 3 lalu 4 ke favorit | favorit = [3, 4] |
| S3 simpan 4 lagi (duplikat) | ditolak, favorit tetap [3, 4] |
| S4 kurang sampai 0 lalu kurang lagi | tetap 0, tidak negatif |
| S5 reset | hitung = 0, favorit [3, 4] tidak berubah |
| S6 hapus favorit 3; hapus 99 (tak ada) | favorit = [4], tidak error |
| S7 tiap `setState` memicu 1x `build` ulang | total 18 build, UI selalu sinkron dengan state |

Output akhir: `SEMUA SIMULASI L25 LULUS.`

## Batasan — dibaca dengan jujur

**Flutter/Dart TIDAK terpasang di VM ini** (`flutter: command not found`, `dart: command not found`, dicek 2026-11-21). Karena itu kode Dart di `r1_penghitung.dart` ditulis lengkap dan rapi seolah akan dikompilasi, tetapi **tidak bisa dikompilasi/dijalankan di sini**. Yang dijalankan dan diverifikasi secara nyata adalah **simulasi logika Python** di atas — perilaku state-nya sama, tetapi bukan eksekusi Flutter.

## Kuis

**Soal:** Apa fungsi utama memanggil setState di Flutter?

**Pilihan:**
0. Mengubah variabel tanpa memberitahu Flutter
1. Memberitahu Flutter bahwa state berubah sehingga tampilan dibangun ulang
2. Menghapus seluruh widget dari layar
3. Menyimpan data ke database

**Jawaban saya: indeks 1.**

**Penalaran (sebelum cross-check):** `setState` menandai widget sebagai "kotor" (dirty) dan menjadwalkan pemanggilan `build` ulang, sehingga tampilan diperbarui dari nilai state yang baru. Pilihan 0 justru kebalikannya — mengubah variabel tanpa `setState` itulah yang membuat Flutter tidak tahu dan tampilan tidak berubah. Pilihan 2 salah (setState tidak menghapus widget), pilihan 3 salah (setState tidak ada hubungannya dengan database).

**Cross-check dengan kunci di JSON:** `quizAnswer = 1` — **cocok** dengan jawaban saya.

---

## Putaran 2 (reviewId 48)

### Latihan baru — "Keranjang Belanja Mini"

- **File Dart:** `review2_keranjang.dart` — aplikasi lengkap: 4 produk tetap (Kopi Rp15.000, Teh Rp10.000, Roti Rp12.000, Nasi Goreng Rp20.000) dengan kategori Makanan/Minuman; filter kategori (Semua/Makanan/Minuman) sebagai state lokal; keranjang sebagai state aplikasi di widget utama. Tambah produk yang sama menaikkan qty (tanpa duplikat). Tiap item keranjang menampilkan nama, harga satuan, subtotal, tombol +/-, dan ikon hapus; qty 0 → item otomatis terhapus. Total item + total harga dihitung otomatis; tombol "Kosongkan Keranjang" nonaktif saat keranjang kosong, dan pesan "Keranjang masih kosong" tampil. Semua perubahan dibungkus `setState`.
- **File simulasi:** `review2_keranjang_sim.py` — simulasi Python dari logika yang sama (`set_state` meniru `setState` + `build` ulang).

### Hasil simulasi (dijalankan nyata dengan `python3`)

Semua 8 skenario LULUS:

| Skenario | Hasil |
|---|---|
| S1 awal | keranjang kosong, pesan tampil, tombol "Kosongkan" nonaktif |
| S2 Kopi x2 + Teh x1 | tanpa duplikat, 3 item, total Rp40.000 |
| S3 '+' Kopi | qty 3, subtotal Rp45.000, total Rp55.000 |
| S4 '-' Teh sampai 0 | Teh terhapus otomatis, total Rp45.000 |
| S5 tambah Roti lalu hapus | kembali ke total Rp45.000 |
| S6 filter Minuman/Makanan/Semua | daftar tampil benar, keranjang tidak berubah |
| S7 kosongkan keranjang | kosong, pesan tampil, tombol nonaktif |
| S8 tiap `setState` memicu 1x `build` | total 13 build, UI selalu sinkron |

Output akhir: `SEMUA SIMULASI L25 PUTARAN 2 LULUS.`

### Kuis baru (Putaran 2)

**Soal:** Kamu menambahkan item ke sebuah List di dalam StatefulWidget, tetapi daftar di layar tidak berubah sampai kamu melakukan hot reload. Apa penyebab dan perbaikan yang paling tepat?

**Pilihan:**
0. List di Flutter bersifat immutable, jadi kamu harus membuat widget baru dari awal setiap kali menambah item
1. Perubahan data terjadi, tetapi Flutter tidak diberi tahu untuk membangun ulang UI; bungkus perubahan itu di dalam setState(() { ... })
2. Kamu harus memanggil setState hanya di initState, bukan saat tombol ditekan
3. UI Flutter hanya diperbarui saat aplikasi di-restart, jadi hot reload memang wajib dilakukan setiap kali data berubah

**Jawaban saya: indeks 1.**

**Penalaran (penalaran saya sendiri):** `List` di Dart bersifat mutable — `add` benar-benar mengubah isi list, jadi pilihan 0 salah. Masalahnya bukan datanya, melainkan Flutter tidak tahu data berubah: tanpa `setState`, `build` tidak dipanggil ulang dan layar tetap menampilkan hasil build lama. Membungkus perubahan di `setState` menandai widget sebagai dirty dan menjadwalkan build ulang dari state terbaru. Pilihan 2 salah — `initState` hanya dipanggil sekali saat widget dibuat, bukan saat tombol ditekan; `setState` justru dipanggil dari event handler seperti `onPressed`. Pilihan 3 salah — hot reload hanya alat pengembangan; UI normal diperbarui oleh `setState`, bukan oleh restart.

**Catatan:** kunci jawaban kuis Putaran 2 ini tidak ada di `lessons-2026-11-21.json` (tidak ditemukan `reviewId` 48 di sana), jadi tidak ada cross-check — jawaban di atas murni dari penalaran saya.

### Batasan — dibaca dengan jujur (Putaran 2)

Sama seperti Putaran 1: **Flutter/Dart TIDAK terpasang di VM ini** (`flutter`/`dart` tidak ditemukan, dicek lagi 2026-11-21). Kode Dart di `review2_keranjang.dart` ditulis lengkap dan rapi seolah akan dikompilasi, tetapi **tidak bisa dikompilasi/dijalankan di sini**. Yang dijalankan dan diverifikasi secara nyata adalah **simulasi logika Python** di atas.

---

## Putaran 3 (reviewId 58)

### Latihan baru — "Daftar Tugas Harian"

- **File Dart:** `review3_daftar_tugas.dart` — aplikasi lengkap: TextField + tombol Tambah (tugas kosong/spasi saja ditolak, field dikosongkan setelah ditambah); ketuk tugas atau Checkbox-nya menandai selesai/belum selesai (tugas selesai dicoret); tiga filter Semua/Aktif/Selesai sebagai ChoiceChip — hanya satu aktif, filter hanya mengubah tampilan (`tugasTampil`), data tidak pernah dihapus oleh filter; ringkasan "X dari Y tugas selesai" di bagian atas adalah **getter yang dihitung langsung dari daftar**, bukan variabel terpisah, sehingga selalu sinkron; tombol "Hapus yang Selesai" (nonaktif bila tak ada tugas selesai) dan tombol hapus per item. Semua perubahan — daftar, status selesai, filter — dibungkus `setState`.
- **File simulasi:** `review3_daftar_tugas_sim.py` — simulasi Python dari logika yang sama (`set_state` meniru `setState` + `build` ulang; ringkasan sebagai property yang dihitung tiap render).

### Hasil simulasi (dijalankan nyata dengan `python3`)

Semua 11 skenario LULUS:

| Skenario | Hasil |
|---|---|
| S1 awal | daftar kosong, ringkasan "0 dari 0 tugas selesai" |
| S2 tambah 5 tugas | field dikosongkan tiap kali |
| S3 tugas kosong / hanya spasi | ditolak, daftar tetap 5, tanpa build baru |
| S4 tandai 2 selesai | ringkasan "2 dari 5 tugas selesai" |
| S5 toggle ulang satu tugas | ringkasan turun jadi "1 dari 5 tugas selesai" |
| S6 filter Aktif / Selesai | tampil 4 / 1 tugas, data utuh (5 tugas) |
| S7 hanya satu filter aktif | ganti filter tidak menyisakan dua aktif |
| S8 hapus per item ("Masak") | daftar 4, ringkasan "1 dari 4 tugas selesai" |
| S9 tandai 1 lagi + "Hapus yang Selesai" | sisa 2 tugas aktif, ringkasan "0 dari 2 tugas selesai" |
| S10 hapus tugas tak ada | tidak error, daftar tetap |
| S11 tiap `setState` memicu 1x `build` | total 19 build, UI selalu sinkron |

Output akhir: `SEMUA SIMULASI L25 PUTARAN 3 LULUS.` Tugas akhir: ['Olahraga', 'Tidur cukup'] — "1 dari 2 tugas selesai".

### Kuis baru (Putaran 3)

**Soal:** Aplikasi Flutter memiliki pengaturan tema gelap/terang yang harus dipakai bersama oleh halaman Beranda dan halaman Pengaturan. Jika tema hanya disimpan sebagai state lokal di halaman Beranda, apa masalah yang akan terjadi?

**Pilihan:**
0. Halaman Pengaturan tidak dapat membaca atau mengubah tema yang sama, sehingga tampilan kedua halaman tidak sinkron
1. Aplikasi menjadi lebih cepat karena state tidak perlu dibagikan antarhalaman
2. Tema akan otomatis tersimpan permanen di perangkat
3. setState di halaman Beranda tidak lagi diperlukan

**Jawaban saya: indeks 0.**

**Penalaran (penalaran saya sendiri):** State lokal di `State` halaman Beranda bersifat privat untuk widget itu — halaman Pengaturan adalah widget/route terpisah yang tidak punya akses ke `State` Beranda, jadi ia tidak bisa membaca apalagi mengubah nilai tema yang sama; hasilnya tema di kedua halaman bisa berbeda (tidak sinkron). Solusinya menaikkan state tema ke widget induk bersama atau memakai state management bersama (mis. Provider/InheritedWidget). Pilihan 1 salah — kecepatan bukan masalahnya, dan state yang tidak dibagikan justru membuat fitur bersama mustahil. Pilihan 2 salah — state lokal di memori tidak tersimpan permanen; penyimpanan permanen butuh SharedPreferences/database. Pilihan 3 salah — `setState` tetap diperlukan di Beranda untuk membangun ulang tampilannya saat temanya berubah.

**Catatan:** kunci jawaban kuis Putaran 3 ini tidak ada di `lessons-2026-11-21.json` (tidak ditemukan `reviewId` 58 di sana), jadi tidak ada cross-check — jawaban di atas murni dari penalaran saya.

### Batasan — dibaca dengan jujur (Putaran 3)

Sama seperti Putaran 1 dan 2: **Flutter/Dart TIDAK terpasang di VM ini** (`which flutter dart` tidak menemukan keduanya, dicek lagi 2026-11-21). Kode Dart di `review3_daftar_tugas.dart` ditulis lengkap dan rapi seolah akan dikompilasi, tetapi **tidak bisa dikompilasi/dijalankan di sini**. Yang dijalankan dan diverifikasi secara nyata adalah **simulasi logika Python** di atas.
