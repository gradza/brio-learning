# L17 — Percabangan dan Perulangan (Putaran 1)

**Judul:** Percabangan dan Perulangan: Membuat Program yang Bisa Memutuskan dan Mengulang
**Track:** Fondasi & Algoritma · Level: Pemula · XP: 50

## Ringkasan materi

1. **Percabangan (`if` / `elif` / `else`)** — program memilih jalan berbeda berdasarkan kondisi yang bernilai benar/salah. Kondisi dicek berurutan dari atas ke bawah, jadi ambang pertama yang terpenuhi yang dipakai (mis. `>= 80` dicek sebelum `>= 60`).
2. **Perulangan `for`** — dipakai saat jumlah pengulangan sudah diketahui, mis. mengolah semua harga dalam sebuah daftar.
3. **Perulangan `while`** — dipakai saat pengulangan bergantung pada kondisi, mis. menunggu pengguna mengetik kata tertentu; jumlah iterasinya tidak diketahui di awal.
4. **`break` dan `continue`** — `break` menghentikan seluruh perulangan lebih awal (mis. target sudah ditemukan), `continue` hanya melewati satu item lalu lanjut ke iterasi berikutnya.
5. **Kasus batas wajib diuji** — daftar kosong, nilai tepat di ambang batas (mis. 60), dan satu item saja. Bug klasik: `while` tak berhingga karena kondisi tidak pernah menjadi salah / variabel penghitung lupa diperbarui.

## Latihan

**Tugas:** Minta 5 nilai siswa, cetak tiap nilai + status Lulus (>= 60) / Remedial (< 60), lalu cetak rata-rata dan jumlah siswa yang lulus.

**File:** `r1_nilai.py`
- `status_nilai(nilai)` — percabangan `if/else` penentu status.
- `main()` — `for` 5 kali meminta nilai, mencetak status tiap nilai, lalu menghitung rata-rata dan jumlah lulus dengan `sum()` + kondisi `if` di dalam generator.

**Cara menjalankan:**

```bash
python3 r1_nilai.py
# lalu ketik 5 nilai, satu per baris
# Uji cepat:
printf '40\n60\n75\n90\n100\n' | python3 r1_nilai.py
```

**Output verifikasi (exit 0):**

```
Masukkan nilai siswa ke-1: Nilai 40: Remedial
Masukkan nilai siswa ke-2: Nilai 60: Lulus
Masukkan nilai siswa ke-3: Nilai 75: Lulus
Masukkan nilai siswa ke-4: Nilai 90: Lulus
Masukkan nilai siswa ke-5: Nilai 100: Lulus
Rata-rata: 73.0
Jumlah siswa yang lulus: 4 dari 5
```

**Cek manual:** (40+60+75+90+100)/5 = 365/5 = 73.0 ✓; yang lulus = 60, 75, 90, 100 → 4 orang ✓. Kasus batas teruji: nilai 60 tepat di ambang → Lulus ✓.

## Kuis

**Soal:** Program harus mengulang proses selama pengguna belum mengetik 'selesai'. Perulangan yang paling tepat adalah:

0. `for i in range(5):`
1. `while perintah != 'selesai':`
2. `if perintah == 'selesai':`
3. `def selesai():`

**Jawaban saya: indeks 1 — `while perintah != 'selesai':`**

**Penalaran:** Jumlah pengulangan tidak diketahui di awal — program harus terus berjalan sampai pengguna mengetik 'selesai', bisa 1 kali atau 100 kali. `for range(5)` salah karena jumlahnya tetap. `if` bukan perulangan, hanya sekali cek. `def` hanya mendefinisikan fungsi, bukan mengulang. Jadi `while` dengan kondisi "belum selesai" adalah pola yang tepat. Cross-check dengan `quizAnswer` di JSON: 1 ✓ (sesuai).

---

# L17 — Percabangan dan Perulangan (Putaran 2)

## Latihan baru (reviewId 33)

**Tugas:** Program "Analisis Nilai Kelas Tanpa Batas": minta nilai siswa satu per satu (0-100) dengan `while` sampai pengguna mengetik `-1`. Nilai di luar 0-100 (selain -1) dicetak "Nilai tidak valid, diabaikan!" lalu `continue` tanpa dihitung. Kategori dengan `if-elif-else`: ≥90 = A, ≥75 = B, ≥60 = C, ≥40 = D, <40 = E. Di akhir cetak jumlah tiap kategori, rata-rata, nilai tertinggi/terendah, jumlah lulus (≥60), dan persentase kelulusan. Jika tidak ada nilai valid: "Belum ada data nilai."

**File:** `review2_analisis_nilai.py`
- `kategori_nilai(nilai)` — `if-elif-else` penentu kategori A–E.
- `main()` — `while True` membaca input; `-1` → `break`; nilai di luar 0-100 → pesan + `continue`; nilai valid dikumpulkan dan kategorinya dihitung. Statistik akhir memakai `sum()`, `max()`, `min()`, dan hitung lulus dengan generator.

**Cara menjalankan:**

```bash
printf '95\n82\n70\n55\n30\n105\n-5\n88\n-1\n' | python3 review2_analisis_nilai.py
```

**Output verifikasi (exit 0):**

```
Masukkan nilai (0-100, -1 untuk berhenti): Nilai tidak valid, diabaikan!
Masukkan nilai (0-100, -1 untuk berhenti): Nilai tidak valid, diabaikan!
--- Hasil Analisis ---
Jumlah nilai valid : 6
Kategori A : 1
Kategori B : 2
Kategori C : 1
Kategori D : 1
Kategori E : 1
Rata-rata          : 70.0
Nilai tertinggi    : 95
Nilai terendah     : 30
Jumlah lulus       : 4 siswa (66.67%)
```

**Cek manual:** Nilai valid = 95, 82, 70, 55, 30, 88 → 6 nilai; 105 dan -5 ditolak ✓. Jumlah = 420, rata-rata 420/6 = 70.0 ✓. Tertinggi 95, terendah 30 ✓. Kategori: 95→A, 82→B, 88→B, 70→C, 55→D, 30→E → A=1, B=2, C=1, D=1, E=1 ✓. Lulus (≥60): 95, 82, 70, 88 → 4 siswa, 4/6 = 66.67% ✓. Semua cocok dengan hasil benar di soal. Kasus batas teruji: input hanya `-1` → "Belum ada data nilai." ✓

## Kuis baru (Putaran 2)

**Soal:** Perhatikan potongan kode: `for i in range(1, 6): if i % 2 == 0: continue; print(i)`. Angka apa saja yang akan dicetak?

0. 1, 2, 3, 4, 5
1. 1, 3, 5
2. 2, 4
3. 1, 3

**Jawaban saya: indeks 1 — "1, 3, 5"**

**Penalaran:** `range(1, 6)` menghasilkan 1, 2, 3, 4, 5. Untuk tiap `i`, jika `i % 2 == 0` (genap) maka `continue` melompati `print(i)` dan lanjut ke iterasi berikutnya — jadi 2 dan 4 tidak dicetak. Yang tersisa dan dicetak adalah bilangan ganjil: 1, 3, 5. Pilihan 0 salah karena 2 dan 4 dilewati `continue`; pilihan 2 terbalik (itu justru yang dilewati); pilihan 3 salah karena 5 juga ganjil dan ikut tercetak.

---

# L17 — Percabangan dan Perulangan (Putaran 3)

## Latihan baru (reviewId 50)

**Tugas:** Program "Analisis Nilai Kelas": minta nilai satu per satu (0-100) dengan `while` sampai pengguna mengetik `-1`. Nilai di luar 0-100 (selain -1) dicetak "Nilai tidak valid, coba lagi." dan tidak dihitung. Kategori dengan `if-elif-else`: ≥90 = A (Sangat Baik), 75-89 = B (Baik), 60-74 = C (Cukup), <60 = D (Remedial). Selama perulangan hitung jumlah nilai valid, total, tertinggi, terendah, dan jumlah tiap kategori. Di akhir cetak rata-rata, tertinggi, terendah, jumlah lulus (≥60), dan jumlah tiap kategori; jika langsung `-1` tanpa nilai valid: "Belum ada data nilai yang dimasukkan."

**File:** `review3_analisis_nilai.py`
- `kategori_nilai(nilai)` — `if-elif-else` penentu kategori A–D.
- `main()` — `while True` membaca input; `-1` → `break`; nilai di luar 0-100 → pesan + `continue` (juga untuk input bukan angka via `try/except ValueError`); nilai valid memperbarui jumlah, total, tertinggi, terendah, lulus, dan hitungan kategori. Statistik akhir memakai pembagian total/jumlah (tanpa `sum()`/`max()`/`min()` agar akumulasi selama perulangan terlihat eksplisit).

**Cara menjalankan:**

```bash
printf '95\n82\n70\n55\n105\n-5\n88\n-1\n' | python3 review3_analisis_nilai.py
printf -- '-1\n' | python3 review3_analisis_nilai.py
```

**Output verifikasi (exit 0):**

```
Masukkan nilai (0-100, -1 untuk berhenti): Nilai tidak valid, coba lagi.
Masukkan nilai (0-100, -1 untuk berhenti): Nilai tidak valid, coba lagi.
--- Hasil Analisis ---
Jumlah nilai valid : 5
Rata-rata          : 78.0
Nilai tertinggi    : 95
Nilai terendah     : 55
Jumlah lulus       : 4 siswa
Kategori A         : 1
Kategori B         : 2
Kategori C         : 1
Kategori D         : 1
```

**Cek manual:** Nilai valid = 95, 82, 70, 55, 88 → 5 nilai; 105 dan -5 ditolak dengan pesan ✓. Jumlah = 390, rata-rata 390/5 = 78.0 ✓. Tertinggi 95, terendah 55 ✓. Kategori: 95→A, 82→B, 88→B, 70→C, 55→D → A=1, B=2, C=1, D=1 ✓. Lulus (≥60): 95, 82, 70, 88 → 4 siswa ✓. Semua cocok dengan hasil benar di soal. Kasus kosong teruji: input hanya `-1` → "Belum ada data nilai yang dimasukkan." (exit 0) ✓

## Kuis baru (Putaran 3)

**Soal:** Perhatikan kode Python berikut: `angka = 0; while angka < 5: angka += 1; if angka == 3: continue; print(angka)`. Bilangan apa saja yang akan dicetak oleh program tersebut?

0. 1, 2, 4, 5
1. 1, 2, 3, 4, 5
2. 1, 2, 4
3. 0, 1, 2, 4, 5

**Jawaban saya: indeks 0 — "1, 2, 4, 5"**

**Penalaran:** Lacak per iterasi: `angka` mulai 0. Iterasi 1: `angka` jadi 1 (bukan 3) → cetak 1. Iterasi 2: jadi 2 → cetak 2. Iterasi 3: jadi 3 → `continue` melompati `print(angka)`, jadi 3 tidak dicetak, tapi perulangan lanjut karena `angka += 1` sudah terjadi sebelum `continue` (tidak ada loop tak berhingga). Iterasi 4: jadi 4 → cetak 4. Iterasi 5: jadi 5 → cetak 5. Lalu kondisi `angka < 5` salah, perulangan berhenti. Jadi yang tercetak: 1, 2, 4, 5. Pilihan 1 salah karena 3 dilewati `continue`; pilihan 2 salah karena 5 ikut tercetak (5 < 5 baru dicek setelah `angka` jadi 5 dan tercetak); pilihan 3 salah karena 0 tidak pernah dicetak — `print` selalu setelah `angka += 1`.
