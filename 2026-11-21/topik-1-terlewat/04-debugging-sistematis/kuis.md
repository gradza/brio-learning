# Kuis — Debugging Sistematis (3 soal)

## Soal 1
Program crash dengan `IndexError: list index out of range` pada `data[len(data)]` untuk list berisi 3 elemen. Perbaikan yang benar adalah…
- A. `data[len(data) + 1]`
- B. `data[len(data) - 1]` atau `data[-1]`
- C. Membungkusnya dengan `try/except: pass`
- D. Menghapus baris itu

**Jawaban: B**
**Alasan:** Indeks Python 0-based: list panjang 3 punya indeks valid 0–2. `len(data)` = 3 di luar rentang. `try/except: pass` hanya menyembunyikan error, bukan memperbaiki.

## Soal 2
Saat debugging, mengapa sebaiknya mengubah satu hal dalam satu waktu?
- A. Agar kode terlihat lebih rapi
- B. Agar jelas perubahan mana yang memperbaiki bug — kalau lima hal diubah sekaligus dan bug hilang, penyebab sebenarnya tidak diketahui
- C. Agar program berjalan lebih cepat
- D. Tidak ada alasan, mengubah banyak hal sekaligus lebih efisien

**Jawaban: B**
**Alasan:** Debugging adalah eksperimen: satu variabel diubah, hasilnya diamati. Mengubah banyak hal sekaligus menghancurkan kemampuan menyimpulkan penyebab.

## Soal 3
Apa itu tes regresi dan kapan ditulis?
- A. Tes yang ditulis sebelum ada bug, untuk mencegah semua bug
- B. Tes yang mereproduksi bug yang sudah diperbaiki — gagal sebelum perbaikan, lulus sesudahnya — agar bug yang sama tidak kembali diam-diam saat kode diubah lagi
- C. Tes yang hanya dijalankan sekali lalu dihapus
- D. Tes yang menguji kecepatan program

**Jawaban: B**
**Alasan:** Tes regresi mengunci perbaikan: ia membuktikan bug beres sekarang dan akan menangkapnya kalau bug itu muncul lagi di masa depan.
