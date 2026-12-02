# NOTES — Topik 1 System Design: Debugging Sistematis

## File yang dibuat
- `materi.md` — ringkasan 8 poin (debugging sebagai proses, reproduksi, baca traceback, hipotesis, isolasi/bisect, print/logging/debugger/rubber duck, perbaiki akar masalah, tes regresi).
- `program_buggy.py` — program Python yang sengaja mengandung 3 bug (IndexError, logika rata-rata salah, KeyError).
- `program_fixed.py` — versi diperbaiki (plus guard list kosong).
- `test_regresi.py` — 3 tes regresi, satu per bug, plus kasus tepi list kosong.
- `debug.md` — laporan proses per bug: gejala → reproduksi → hipotesis → isolasi → perbaikan → verifikasi, plus pelajaran.
- `kuis.md` — 3 soal pilihan ganda + jawaban + alasan.

## Hasil eksekusi
- `python3 program_buggy.py` → crash seperti yang dirancang: `IndexError: list index out of range` di `data[len(data)]` (exit code 1). Bug 2 & 3 tertutup oleh crash ini, jadi dibuktikan terpisah dengan memanggil fungsinya langsung:
  - `rata_rata([70,80,90])` versi buggy → **120.0** (seharusnya 80.0 — bug logika terbukti).
  - `ambil_nilai({"nama": "Brio", "skor": 85})` versi buggy → `KeyError: 'nilai'` (terbukti).
- `python3 program_fixed.py` → output benar: `Terakhir: 90`, `Rata-rata: 80.0`, `Nilai siswa: 85`.
- `python3 test_regresi.py` → **3/3 lulus** (exit code 0): Bug 1 (elemen terakhir benar + list kosong → ValueError), Bug 2 (80.0, [10,20] → 15.0, [] → 0.0), Bug 3 (kunci 'skor' → 85).

## Kendala
- Tidak ada kendala berarti. Satu catatan proses: karena Bug 1 crash di baris pertama, Bug 2 (hasil salah tanpa crash) dan Bug 3 baru terlihat setelah perbaikan bertahap — ini justru mendemonstrasikan pelajaran di materi: perbaiki satu per satu dan jalankan ulang setiap kali, karena bug yang crash menutupi bug yang diam-diam salah hasil.
