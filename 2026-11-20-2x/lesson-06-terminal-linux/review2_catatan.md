# Putaran 2 — Catatan Misi Merapikan Folder (L6 Terminal & Linux)

**Pelajaran:** L6 DevOps — Terminal dan Linux Dasar: Navigasi, File, dan Perintah Penting
**Review ID:** 7 | **Putaran:** 2 dari 3 | **Tanggal:** 2026-11-20
**Log lengkap:** `review2_log-terminal.txt` (semua perintah benar-benar dijalankan di terminal)

## Ringkasan Hasil

- Struktur `lab-organisasi/tugas/2026` dan `lab-organisasi/arsip/backup` dibuat dengan satu perintah `mkdir -p`.
- Lima file dibuat (`laporan.txt`, `data.csv`, `catatan-penting.txt`, `sementara.tmp`, `.rencana.txt` tersembunyi) dan terlihat lewat `ls -la`.
- `laporan.txt` + `catatan-penting.txt` dipindah ke `tugas/2026`; `data.csv` ke `arsip`; salinan cadangan `laporan-backup.txt` dibuat di `arsip/backup`; `catatan-penting.txt` diganti nama menjadi `catatan-final.txt` dengan `mv`.
- Navigasi `cd ..` (ke `tugas`) dan `cd -` (kembali ke `tugas/2026`) dibuktikan dengan `pwd`.
- Isi `.rencana.txt` dicatat dengan `cat`, lalu `sementara.tmp` dan `.rencana.txt` dihapus dengan `rm`.
- `rmdir arsip/backup` **gagal** dengan benar: `Directory not empty`, karena folder itu berisi `laporan-backup.txt`. `rmdir` hanya mau menghapus folder yang sudah kosong — persis sesuai harapan latihan.
- Bukti akhir `ls -R lab-organisasi` tercatat di log.

## Perintah yang Paling Berisiko jika Salah Ketik dan Mengapa

**`rm` — terutama `rm -rf` — adalah perintah paling berbahaya.**

1. **Penghapusan bersifat permanen:** tidak ada Recycle Bin/Trash di terminal. File yang terhapus dengan `rm` tidak bisa dikembalikan dengan `Ctrl+Z` atau dari tempat sampah.
2. **Tidak ada konfirmasi bawaan:** `rm` langsung menghapus tanpa bertanya (kecuali dipasang alias `rm -i`). Satu huruf salah ketik pada path bisa menghapus folder yang salah.
3. **`rm -rf` memperbesar kerusakan:** `-r` menghapus rekursif dan `-f` mematikan semua peringatan. Kombinasi klasik yang fatal adalah `rm -rf /` atau `rm -rf ~` — seluruh sistem atau home bisa lenyap dalam sekejap.
4. **Bahkan tanpa `-rf`, `rm` pada file penting tetap fatal** — misalnya salah ketik `rm *.tmp` menjadi `rm *` akan menghapus semua file di direktori aktif.

**Peringkat risiko lain:** `mv` juga berisiko karena menimpa file tujuan tanpa peringatan (`mv a.txt b.txt` menghapus isi lama `b.txt`); `cp` relatif aman karena hanya menambah/menimpa salinan; `mkdir`/`ls`/`pwd`/`cd` hampir tidak berisiko.

**Kebiasaan aman yang kupakai:** selalu `pwd` + `ls` dulu sebelum `rm`, gunakan path lengkap/eksplisit, hindari `rm -rf` kecuali benar-benar perlu, dan cadangkan dulu file penting (seperti `laporan-backup.txt` pada latihan ini) sebelum menghapus apa pun.
