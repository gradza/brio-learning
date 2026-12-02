# Debug Sistematis — Laporan Proses (program_buggy.py → program_fixed.py)

Program: pengolah nilai siswa sederhana (3 fungsi). Dijalankan dengan `python3 program_buggy.py`.

## Bug 1 — IndexError di `ambil_terakhir`

- **Gejala:** Program crash segera saat dijalankan. Traceback (baris terakhir):
  `IndexError: list index out of range` di `return data[len(data)]`.
- **Reproduksi:** `python3 program_buggy.py` dengan `DATA_NILAI = [70, 80, 90]` — selalu crash, 100% bisa direproduksi. Minimal: `ambil_terakhir([5])` juga crash.
- **Hipotesis:** Indeks list Python 0-based: untuk list panjang 3, indeks valid 0–2. `len(data)` = 3 berada di luar rentang.
- **Isolasi:** Di REPL: `[70,80,90][3]` → IndexError; `[70,80,90][2]` → 90; `[70,80,90][-1]` → 90. Hipotesis terbukti: indeksnya yang salah, bukan datanya.
- **Perbaikan:** `data[len(data)]` → `data[-1]`, plus guard `if not data: raise ValueError(...)` agar list kosong memberi pesan yang jelas, bukan IndexError.
- **Verifikasi:** Tes regresi 1 lulus — `ambil_terakhir([70,80,90]) == 90`, list kosong → ValueError.

## Bug 2 — Logika salah di `rata_rata` (hasil 120, bukan 80)

- **Gejala:** Tidak ada crash — ini yang berbahaya. Program berjalan tapi hasilnya salah: `rata_rata([70,80,90])` menghasilkan 120.0, padahal yang benar 80.0. Bug ini baru terlihat karena Bug 1 diperbaiki dulu (program crash sebelum mencapai baris ini).
- **Reproduksi:** Panggil `rata_rata([70, 80, 90])` langsung — selalu 120.0. Nilai yang diharapkan diketahui dari hitungan tangan: (70+80+90)/3 = 80.
- **Hipotesis:** Pembagi salah — kode memakai `len(data) - 1` (= 2), jadi 240/2 = 120. Dugaan penyebab: tertukar dengan rumus varians sampel (yang memang memakai n−1) atau off-by-one.
- **Isolasi:** Memanggil fungsi langsung (melewati Bug 1): `rata_rata([70,80,90])` → `120.0` (terbukti, output terminal). `print(sum(data), len(data))` → 240 dan 3; 240/2 = 120 cocok dengan output salah, 240/3 = 80 cocok dengan yang diharapkan. Hipotesis terbukti.
- **Perbaikan:** Pembagi → `len(data)`. Tambahan: list kosong mengembalikan 0.0 agar tidak `ZeroDivisionError` (kasus tepi yang ditemukan saat menguji perbaikan).
- **Verifikasi:** Tes regresi 2 lulus — `rata_rata([70,80,90]) == 80.0`, `[10,20]` → 15.0, `[]` → 0.0.

## Bug 3 — KeyError di `ambil_nilai`

- **Gejala:** Crash setelah dua bug di atas diperbaiki: `KeyError: 'nilai'` di `return siswa["nilai"]`.
- **Reproduksi:** `ambil_nilai({"nama": "Brio", "skor": 85})` — selalu crash.
- **Hipotesis:** Kunci dict tidak cocok — data memakai kunci `'skor'`, kode meminta `'nilai'`. Kemungkinan: nama kunci berubah saat data dibuat, tapi kode tidak ikut diubah.
- **Isolasi:** Memanggil fungsi langsung: `ambil_nilai({"nama": "Brio", "skor": 85})` → `KeyError: 'nilai'` (terbukti, output terminal). `print(SISWA.keys())` → `dict_keys(['nama', 'skor'])` — tidak ada `'nilai'`. Hipotesis terbukti.
- **Perbaikan:** `siswa["nilai"]` → `siswa["skor"]`. (Perbaikan akar masalah: samakan nama kunci; alternatif yang lebih defensif adalah `.get()` — tidak dipakai di sini karena kunci 'skor' memang wajib ada.)
- **Verifikasi:** Tes regresi 3 lulus — `ambil_nilai({"nama": "Brio", "skor": 85}) == 85`.

## Pelajaran dari sesi ini
1. Bug yang crash (Bug 1 & 3) menutupi bug yang diam-diam salah hasil (Bug 2) — perbaiki satu per satu, jalankan ulang setiap kali, jangan perbaiki ketiganya sekaligus tanpa verifikasi per langkah.
2. Pesan error terakhir di traceback langsung menunjuk baris dan penyebabnya; membacanya menghemat waktu dibanding menebak.
3. Mengetahui jawaban yang diharapkan (hitungan tangan: 80) adalah kunci mendeteksi bug logika — tanpa itu, 120 terlihat "normal".
4. Semua perbaikan dikunci dengan tes regresi di `test_regresi.py` (3/3 lulus) agar ketiga bug tidak kembali diam-diam.
