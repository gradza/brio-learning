# Topik 1 — Debugging Sistematis

**Jalur:** System Design · **Tanggal:** Sabtu 2026-11-21 · **Status:** Topik 1 yang terlewat dari set hari ini (tidak ada pelajarannya di Space — dipelajari sebagai latihan file nyata)

## 1. Debugging adalah proses, bukan tebakan
Debugging sistematis = metode ilmiah versi programmer: amati gejala → buat hipotesis → uji hipotesis dengan eksperimen kecil → simpulkan. Menebak-nebak dan mengubah kode acak ("shotgun debugging") sering menambah bug baru. Aturan emas: **jangan ubah kode sebelum memahami bugnya** — kecuali perubahan itu sendiri adalah eksperimen yang hasilnya dicatat.

## 2. Langkah 1: reproduksi bug secara andal
Bug yang tidak bisa direproduksi tidak bisa diperbaiki dengan yakin. Buat kasus reproduksi minimal: input terkecil yang masih memicu bug, dan tulis langkah persisnya (perintah, input, output yang diharapkan vs yang terjadi). Kalau bug hanya muncul "kadang-kadang", catat kondisi pemicunya (urutan, waktu, data) — itu petunjuk, bukan kebetulan. Simpan reproduksi sebagai tes agar bug yang sama tidak kembali diam-diam.

## 3. Langkah 2: baca error dan traceback dari bawah ke atas
Traceback Python dibaca dari bawah: baris terakhir adalah jenis error dan pesannya (`IndexError: list index out of range`), baris di atasnya adalah tumpukan panggilan yang mengarah ke sana. Jangan panik melihat traceback panjang — fokus pada baris terakhir dan baris kode *milikmu* yang paling bawah di tumpukan (bukan kode library). Pesan error sering sudah menyebutkan variabel dan nilai yang bermasalah.

## 4. Langkah 3: buat hipotesis, lalu uji satu per satu
Hipotesis yang baik spesifik dan bisa dibantah: "fungsi `rata_rata` membagi dengan `len(data) - 1`, bukan `len(data)`" — bukan "mungkin ada yang salah di perhitungan". Uji dengan eksperimen terkecil: panggil fungsi dengan input yang nilainya sudah diketahui jawabannya, cetak nilai tengah (`print`), atau pakai debugger. Ubah **satu hal** dalam satu waktu; kalau mengubah lima hal sekaligus dan bug hilang, kamu tidak tahu mana yang memperbaikinya.

## 5. Langkah 4: isolasi dengan pengujian kecil (bisect)
Perkecil ruang pencarian: komentari separuh kode, ganti input dengan data tiruan, atau uji fungsi sendirian di REPL. Teknik *binary search* pada kode: kalau bug hilang saat separuh kode dimatikan, bug ada di separuh yang dimatikan. Teknik yang sama berlaku pada riwayat Git: `git bisect` menemukan commit pertama yang memperkenalkan bug.

## 6. Alat: print, logging, dan debugger
- `print()` cepat untuk memeriksa nilai di titik tertentu — tapi hapus setelah selesai, atau ganti dengan `logging`.
- `logging` (level DEBUG/INFO/WARNING) bisa dinyalakan-dimatikan tanpa mengubah kode dan memberi jejak waktu.
- **Debugger** (`pdb` / breakpoint di IDE): jeda eksekusi, periksa variabel, jalankan baris demi baris. Pakai debugger saat print tidak cukup — mis. bug hanya muncul di iterasi ke-1000 atau di dalam loop bersarang.
- Rubber duck debugging: jelaskan masalah dengan suara keras (ke bebek karet, rekan, atau tulisan) — memaksa otak menyusun asumsi yang selama ini implisit, dan asumsi yang salah sering terlihat saat diucapkan.

## 7. Langkah 5: perbaiki akar masalah, bukan gejalanya
Menambah `try/except: pass` agar error hilang adalah menyembunyikan bug, bukan memperbaiki. Perbaiki penyebabnya (validasi input, perbaiki logika, tangani kasus kosong) dan pastikan perbaikan tidak merusak perilaku lain. Kalau perbaikan terasa seperti "tambal sulam", kemungkinan desainnya yang perlu diubah — catat sebagai utang teknis.

## 8. Langkah 6: tes regresi — buktikan bug beres dan tidak kembali
Setelah diperbaiki, jalankan lagi kasus reproduksi, lalu tulis sebagai **tes regresi** otomatis: tes yang gagal sebelum perbaikan dan lulus sesudahnya. Jalankan seluruh test suite untuk memastikan tidak ada yang rusak di tempat lain. Bug yang sudah diperbaiki tanpa tes regresi adalah bug yang akan kembali saat seseorang mengubah kode itu lagi.

```python
# Contoh tes regresi (pytest / assert sederhana)
def test_rata_rata_list_kosong():
    assert rata_rata([]) == 0  # dulu: ZeroDivisionError
```
