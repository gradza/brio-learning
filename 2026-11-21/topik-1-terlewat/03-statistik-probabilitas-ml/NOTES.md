# NOTES — Topik 1 AI: Statistik dan Probabilitas untuk ML

## File yang dibuat
- `materi.md` — ringkasan 7 poin (mean/median/mode, varians/std dev, distribusi normal & z-score, probabilitas dasar & Bayes, korelasi vs kausalitas, praktik ML: leakage/outlier/sampling, tabel rumus).
- `statistik.py` — perhitungan dari dataset buatan (nilai ujian 20 siswa + jam belajar), dua cara: Python murni (`statistics`) dan numpy, plus histogram, z-score, dan contoh Bayes.
- `kuis.md` — 3 soal pilihan ganda + jawaban + alasan.

## Hasil eksekusi
- `python3 statistik.py` → **semua asersi lulus**:
  - Mean **82,50**; median **84,5**; tidak ada mode tunggal (semua nilai muncul 1x); min 55 / max 100.
  - Varians (populasi) **147,55**; std dev populasi **12,15**; std dev sampel **12,46**.
  - Histogram (bin 10): 50–59: 1, 60–69: 2, 70–79: 4, 80–89: 6, 90–99: 6, 100–109: 1.
  - Dalam mean ±1 std: 12/20 = **60%** (teori normal ~68%); ±2 std: 19/20 = **95%** (teori ~95%) — dataset kecil, jadi 60% vs 68% wajar.
  - Z-score: nilai 55 → −2,26; 82 → −0,04; 100 → +1,44. Outlier (|z| > 3): tidak ada.
  - Korelasi Pearson jam belajar vs nilai: **r = 0,9802** (Python murni dan numpy sama, selisih < 1e-9).
  - Bayes: P(lulus) = 0,50; P(lulus | belajar ≥10 jam) = 1,00 (konsisten dengan rumus Bayes: 0,80 × 0,50 / 0,40 = 1,00).

## Kendala
- **Tidak perlu `pip install numpy`** — numpy 1.26.4 sudah tersedia di VM, jadi cek silang numpy vs Python murni langsung bisa dilakukan.
- Dataset buatan dan sengaja berkorelasi sangat kuat (r = 0,98) — angka itu milik dataset latihan ini, bukan klaim umum tentang belajar dan nilai di dunia nyata. Catatan korelasi ≠ kausalitas ada di materi dan kuis.
- Satu perbaikan saat penulisan: baris mode awal mencetak seluruh list multimode (membingungkan); diperbaiki menjadi "tidak ada mode tunggal (semua nilai muncul 1x)" dan skrip dijalankan ulang — output di atas adalah hasil jalankan ulang tersebut.
