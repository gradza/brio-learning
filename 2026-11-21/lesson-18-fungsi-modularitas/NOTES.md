# L18 — Fungsi dan Modularitas Kode (Putaran 1)

**Judul:** Fungsi dan Modularitas Kode: Memecah Masalah Besar Menjadi Fungsi Kecil
**Track:** Fondasi & Algoritma · Level: Pemula · XP: 50

## Ringkasan materi

1. **Fungsi** — blok kode bernama yang menerima masukan, mengerjakan satu tugas, dan mengembalikan hasil. Tanpa fungsi, kode panjang dipenuhi pengulangan yang sulit dilacak saat ada kesalahan.
2. **Parameter & `return`** — parameter (termasuk nilai bawaan, mis. `diskon_persen=0`) membuat fungsi fleksibel; `return` membuat hasilnya bisa dipakai lagi (disimpan ke variabel, diteruskan ke fungsi lain). Fungsi yang mengembalikan nilai jauh lebih mudah diuji daripada yang hanya mencetak.
3. **Modularitas** — pecah program besar menjadi bagian kecil yang jelas tugasnya. Satu fungsi = satu hal saja, mis. menghitung total, bukan sekaligus menghitung + mencetak struk + menyimpan ke database.
4. **Penamaan & tanda untuk memecah** — nama fungsi menjelaskan aksinya (`hitung_total`, `tampilkan_struk`, bukan `f`/`proses`). Fungsi yang terlalu panjang atau butuh terlalu banyak parameter adalah tanda ia perlu dipecah lagi.
5. **Angka ajaib** — ganti angka seperti 0.9 yang tersebar di kode dengan konstanta bernama (mis. `DISKON_MEMBER_PERSEN = 10`).

## Latihan

**Tugas:** Pecah program kasir sederhana menjadi minimal tiga fungsi — `hitung_subtotal`, `hitung_diskon`, `tampilkan_struk` — masing-masing satu tugas, dipanggil dari sebuah fungsi utama. Uji dengan dua transaksi berbeda.

**File:** `r1_kasir.py`
- `hitung_subtotal(harga, jumlah)` — satu tugas: harga × jumlah.
- `hitung_diskon(subtotal, diskon_persen=0)` — satu tugas: besar potongan.
- `hitung_total(harga, jumlah, diskon_persen=0)` — menggabungkan dua fungsi kecil (subtotal − diskon).
- `tampilkan_struk(...)` — satu tugas: hanya mencetak, tanpa menghitung.
- `proses_transaksi(...)` — satu transaksi: hitung total lalu tampilkan struk.
- `main()` — fungsi utama yang memanggil dua transaksi berbeda.

**Cara menjalankan:**

```bash
python3 r1_kasir.py
```

**Output verifikasi (exit 0):**

```
--- Struk: Buku ---
Harga satuan : Rp50,000
Jumlah       : 2
Subtotal     : Rp100,000
Diskon 10%   : Rp10,000
TOTAL        : Rp90,000

--- Struk: Pensil ---
Harga satuan : Rp5,000
Jumlah       : 5
Subtotal     : Rp25,000
Diskon 0%   : Rp0
TOTAL        : Rp25,000

Total seluruh transaksi: Rp115,000
```

**Cek manual:** Transaksi 1: 50.000 × 2 = 100.000, diskon 10% = 10.000 → 90.000 ✓ (sama dengan contoh di materi: `hitung_total(50000, 2, 10)` = 90.000). Transaksi 2: 5.000 × 5 = 25.000, tanpa diskon ✓. Total gabungan 90.000 + 25.000 = 115.000 ✓. Nilai bawaan `diskon_persen=0` teruji di transaksi 2 ✓.

## Kuis

**Soal:** Apa peran utama perintah return dalam sebuah fungsi?

0. Agar hasil fungsi bisa dipakai lagi oleh kode lain
1. Agar program berjalan lebih lambat
2. Agar fungsi tidak bisa dipanggil ulang
3. Agar semua variabel menjadi global

**Jawaban saya: indeks 0 — "Agar hasil fungsi bisa dipakai lagi oleh kode lain"**

**Penalaran:** `return` menyerahkan nilai keluar dari fungsi sehingga pemanggil bisa menyimpannya ke variabel atau meneruskannya ke fungsi lain — contohnya `total_buku = hitung_total(...)` lalu dipakai `tampilkan_struk`. Pilihan 1 salah (return tidak memperlambat program), pilihan 2 salah (fungsi dengan return justru bisa dipanggil berulang kali), pilihan 3 salah (variabel lokal tetap lokal; return tidak mengubah scope). Cross-check dengan `quizAnswer` di JSON: 0 ✓ (sesuai).

---

# L18 — Fungsi dan Modularitas Kode (Putaran 2)

## Latihan baru (reviewId 34)

**Tugas:** Program Rapor Mini untuk 3 siswa dari nol (bukan program kasir), dipecah menjadi minimal 5 fungsi kecil yang masing-masing satu tugas, semuanya dipanggil dan diatur alurnya dari `main()`.

**File:** `review2_rapor_mini.py`
- `validasi_nilai(nilai)` — satu tugas: cek nilai di rentang 0-100 (mengembalikan `True`/`False`).
- `hitung_rata_rata(daftar_nilai)` — satu tugas: murni menghitung dan mengembalikan rata-rata, tanpa input atau print.
- `tentukan_grade(rata_rata)` — satu tugas: rata-rata → A/B/C/D/E.
- `tentukan_kelulusan(rata_rata)` — satu tugas: Lulus (≥60) atau Remedial.
- `tampilkan_rapor(nama, rata_rata, grade, status)` — satu tugas: hanya mencetak hasil.
- `proses_siswa(nama, nilai_mentah)` — alur satu siswa: validasi tiap nilai (yang tidak valid ditolak dengan pesan), lalu pakai fungsi-fungsi di atas.
- `main()` — hanya mengatur alur: memanggil `proses_siswa` untuk 3 siswa berbeda; tidak menghitung sendiri.

**Cara menjalankan:**

```bash
python3 review2_rapor_mini.py
```

**Output verifikasi (exit 0):**

```
--- Rapor Budi ---
Rata-rata : 87.67
Grade     : B
Status    : Lulus

--- Rapor Citra ---
Rata-rata : 57.67
Grade     : D
Status    : Remedial

[Dewi] Nilai 105 tidak valid, ditolak!
[Dewi] Nilai -5 tidak valid, ditolak!
--- Rapor Dewi ---
Rata-rata : 75.00
Grade     : B
Status    : Lulus
```

**Cek manual:** Budi (85+90+88)/3 = 263/3 = 87.67 → B, Lulus ✓. Citra (55+60+58)/3 = 173/3 = 57.67 → D, Remedial ✓. Dewi: 105 dan -5 ditolak validasi, nilai valid 70 dan 80 → (70+80)/2 = 75.00 → B, Lulus ✓. `hitung_rata_rata` dan `tentukan_grade` dipakai ulang untuk ketiga siswa tanpa menulis ulang rumus; tidak ada fungsi yang mengerjakan lebih dari satu tugas; `main()` hanya mengatur alur.

## Kuis baru (Putaran 2)

**Soal:** Sebuah fungsi bernama `proses_semua()` sekaligus mengambil input pengguna, menghitung rata-rata nilai, menentukan grade, mencetak rapor, dan menyimpan data ke file. Menurut prinsip modularitas dan satu tugas per fungsi, apa masalah utama dan perbaikan yang paling tepat?

0. Fungsi itu sudah ideal karena semua langkah berurutan dilakukan di satu tempat sehingga program lebih cepat.
1. Fungsi itu melanggar prinsip satu tugas — sulit dibaca, diuji, dan dipakai ulang — jadi harus dipecah menjadi beberapa fungsi kecil, misalnya `ambil_input`, `hitung_rata_rata`, `tentukan_grade`, dan `tampilkan_rapor`.
2. Masalah utamanya hanya namanya terlalu umum; cukup mengganti nama menjadi `proses_semua_data_siswa()` tanpa mengubah isinya.
3. Masalah utamanya adalah fungsi itu tidak menggunakan variabel global, sehingga datanya sulit diakses dari fungsi lain.

**Jawaban saya: indeks 1 — "Fungsi itu melanggar prinsip satu tugas — sulit dibaca, diuji, dan dipakai ulang — jadi harus dipecah menjadi beberapa fungsi kecil, misalnya `ambil_input`, `hitung_rata_rata`, `tentukan_grade`, dan `tampilkan_rapor`."**

**Penalaran:** Satu fungsi yang mengerjakan lima hal berbeda melanggar prinsip "satu fungsi = satu tugas": ia sulit dibaca karena panjang dan bercampur, sulit diuji karena tidak bisa menguji hitung rata-rata tanpa menjalankan input dan penyimpanan file, dan tidak bisa dipakai ulang (misalnya menghitung rata-rata untuk siswa lain tanpa mencetak rapor). Solusinya memecah per tugas, persis seperti latihan Rapor Mini di atas. Pilihan 0 salah — menumpuk semua langkah di satu tempat tidak membuatnya lebih cepat, hanya lebih rapuh. Pilihan 2 salah — mengganti nama tidak memperbaiki struktur. Pilihan 3 salah — tidak memakai variabel global justru praktik yang baik; data seharusnya mengalir lewat parameter dan `return`, bukan global.

---

# L18 — Fungsi dan Modularitas Kode (Putaran 3)

## Latihan baru (reviewId 49)

**Tugas:** Program Laporan Nilai Kelas dari nol (domain berbeda dari kasir), dipecah menjadi minimal 5 fungsi kecil, masing-masing satu tugas dan sekitar 10-15 baris: `hitung_rata_rata(daftar_nilai)`, `tentukan_grade(rata_rata)`, `tentukan_status_lulus(rata_rata)`, `tampilkan_laporan_siswa(nama, rata_rata, grade, status)`, dan `main()`. `hitung_rata_rata` dipakai ulang di dua tempat: rata-rata tiap siswa dan rata-rata kelas. `main()` hanya mengatur alur — tanpa menghitung atau mencetak laporan sendiri. Uji dengan 3 siswa berbeda, termasuk satu siswa tepat di batas lulus dan satu siswa tanpa nilai (daftar kosong harus ditangani tanpa error). Uji `hitung_rata_rata` dan `tentukan_grade` secara mandiri dengan 3 input berbeda tanpa menjalankan seluruh program.

**File:** `review3_laporan_nilai.py`
- `hitung_rata_rata(daftar_nilai)` — satu tugas: murni menghitung; mengembalikan `None` untuk daftar kosong (bukan 0.0 yang menyesatkan, bukan error). Dipakai ulang untuk rata-rata tiap siswa dan rata-rata kelas (dari daftar rata-rata siswa yang bukan `None`).
- `tentukan_grade(rata_rata)` — satu tugas: rata-rata → A (≥90) / B (≥75) / C (≥60) / D; `None` → "-".
- `tentukan_status_lulus(rata_rata)` — satu tugas: ≥60 → Lulus, di bawah itu Remedial, `None` → "Belum ada nilai".
- `tampilkan_laporan_siswa(nama, rata_rata, grade, status)` — satu tugas: hanya mencetak.
- `main()` — hanya mengatur alur: memanggil keempat fungsi di atas untuk 3 siswa, lalu menghitung rata-rata kelas.

**Cara menjalankan:**

```bash
python3 review3_laporan_nilai.py
python3 -c "import review3_laporan_nilai as m; print(m.hitung_rata_rata([100, 80, 90])); print(m.hitung_rata_rata([])); print(m.tentukan_grade(95))"
```

**Output verifikasi (exit 0):**

```
--- Laporan Budi ---
Rata-rata : 87.67
Grade     : B
Status    : Lulus

--- Laporan Citra ---
Rata-rata : 60.00
Grade     : C
Status    : Lulus

--- Laporan Dewi ---
Rata-rata : - (belum ada nilai)
Grade     : -
Status    : Belum ada nilai

Rata-rata kelas: 73.83
```

**Cek manual:** Budi (85+90+88)/3 = 263/3 = 87.67 → B, Lulus ✓. Citra (60+60+60)/3 = 60.00, tepat di batas lulus → C, Lulus ✓. Dewi daftar kosong → `None`, tanpa error, laporan menampilkan "Belum ada nilai" ✓. Rata-rata kelas memakai ulang `hitung_rata_rata` pada [87.67, 60.00] = 147.67/2 = 73.83 ✓ (Dewi dikecualikan karena tidak punya nilai). Uji mandiri fungsi (tanpa menjalankan program): `hitung_rata_rata([100, 80, 90])` = 90.0 ✓, `hitung_rata_rata([])` = `None` ✓, `hitung_rata_rata([50])` = 50.0 ✓, `tentukan_grade(95)` = A ✓, `tentukan_grade(60)` = C ✓, `tentukan_grade(None)` = "-" ✓, `tentukan_status_lulus(59.9)` = Remedial ✓.

**Refleksi (2-3 kalimat):** Fungsi yang paling sulit dipecah adalah `tampilkan_laporan_siswa`, karena godaan terbesarnya adalah menghitung di dalam pencetakan — misalnya menghitung rata-rata langsung di dalam `print` — sehingga laporan dan logika tercampur. Pemecahan membuat bug lebih mudah ditemukan karena tiap fungsi bisa diuji sendirian: saat menguji `hitung_rata_rata([])` secara mandiri langsung terlihat bahwa daftar kosong harus mengembalikan `None`, bukan 0.0, dan ambang grade yang salah akan ketahuan di `tentukan_grade` saja tanpa harus menjalankan seluruh program dan membaca laporan demi laporan.

## Kuis baru (Putaran 3)

**Soal:** Kamu menemukan fungsi `kelola_siswa()` sepanjang 120 baris yang sekaligus menginput data, menghitung nilai, menentukan grade, dan mencetak laporan. Tindakan paling tepat sesuai prinsip fungsi dan modularitas adalah?

0. Membiarkannya begitu saja karena program sudah berjalan dengan benar
1. Menyalin-tempel fungsi itu setiap kali hanya membutuhkan sebagian tugasnya
2. Memecahnya menjadi beberapa fungsi kecil, masing-masing satu tugas, lalu memanggilnya dari fungsi utama
3. Menggabungkan semua tugas lain ke dalam fungsi itu agar program hanya punya satu fungsi

**Jawaban saya: indeks 2 — "Memecahnya menjadi beberapa fungsi kecil, masing-masing satu tugas, lalu memanggilnya dari fungsi utama"**

**Penalaran:** Fungsi 120 baris yang mengerjakan empat hal sekaligus melanggar prinsip "satu fungsi = satu tugas" — persis masalah yang dipecahkan latihan Laporan Nilai Kelas di atas dengan memisahkan `hitung_rata_rata`, `tentukan_grade`, `tentukan_status_lulus`, dan `tampilkan_laporan_siswa`. Setelah dipecah, tiap bagian bisa diuji sendiri (misalnya grade di batas 60 tanpa menjalankan input), dipakai ulang (rata-rata dipakai untuk siswa dan kelas), dan diperbaiki tanpa menyentuh bagian lain. Pilihan 0 salah — "sudah berjalan" bukan berarti mudah dirawat; bug di satu tugas memaksa membaca 120 baris. Pilihan 1 salah — salin-tempel menggandakan bug dan membuat perbaikan harus diulang di banyak tempat. Pilihan 3 salah — itu kebalikan dari modularitas, membuat fungsi makin besar dan rapuh.
