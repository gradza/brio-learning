# NOTES — Topik 1 Mobile: Widget dan Layout di Flutter

## File yang dibuat
- `materi.md` — ringkasan 8 poin (semua widget, Stateless vs Stateful, widget tree/build, Column/Row/Container, constraints, ListView, hot reload vs hot restart, pola aplikasi kecil) dengan contoh kode Dart.
- `main.dart` — aplikasi Flutter lengkap: `MaterialApp` → `Scaffold` → `Column` (teks judul, counter, `Row` tombol Tambah/Reset, `Expanded` + `ListView.builder` daftar tugas dengan `Container`).
- `simulasi_layout.py` — simulasi Python dari logika layout & state `main.dart` (setState, render ulang, aturan constraints).
- `kuis.md` — 3 soal pilihan ganda + jawaban + alasan.

## Hasil eksekusi
- `python3 simulasi_layout.py` → **semua asersi lulus**:
  - Render awal: `Hitungan: 0`, 3 tugas awal.
  - Tekan "Tambah" 2x → `Hitungan: 2`, daftar menjadi 5 item (`Tugas baru #1`, `Tugas baru #2`).
  - Constraints: ListView dibungkus Expanded → OK; tanpa Expanded → `UnboundedHeightError` (sesuai teori Flutter).
  - Tekan "Reset" → `Hitungan: 0`, daftar kosong.
- Output akhir: "SEMUA ASESI SIMULASI LULUS: state, setState/render ulang, constraints, reset."

## Kendala (jujur)
- **Flutter/Dart tidak terpasang di VM** (`which dart flutter` tidak menemukan apa-apa), jadi `main.dart` **tidak bisa dikompilasi/dijalankan**. Yang dijalankan dan diverifikasi adalah simulasinya (`simulasi_layout.py`). Kode Dart ditulis lengkap mengikuti API Flutter yang benar, tapi belum pernah dikompilasi — perlu dicek ulang di mesin dengan Flutter SDK sebelum dianggap "berjalan".
