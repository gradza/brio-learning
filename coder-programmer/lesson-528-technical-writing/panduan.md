# Panduan: Menjalankan Validator Berkas Belajar Coder

Tujuan: membuktikan satu berkas latihan benar-benar lulus, bukan sekadar
ada. Contoh memakai `lesson-523-sre`; pola sama untuk lesson lain.

## Prasyarat
- Python 3.10+ terpasang (`python3 --version`).
- Berkas lesson sudah ada di `~/workspace/brio-belajar/<tanggal>/`.
- Tidak perlu internet dan tidak perlu paket tambahan (stdlib saja).

## Langkah
1. Buka terminal dan masuk ke folder lesson:
   `cd ~/workspace/brio-belajar/2026-12-22/lesson-523-sre`
   (ganti tanggal dan nama folder sesuai lesson yang diperiksa).
2. Jalankan validatornya: `python3 main.py`
3. Baca keluaran dari atas: tiap baris adalah satu pemeriksaan beserta
   angkanya, misalnya error budget dan hasil simulator burn rate.
4. Pastikan baris terakhir berbunyi `PASS lesson-523-sre`.
   <!-- hasil baca ulang kritis: langkah ini awalnya hanya berbunyi
        "periksa hasilnya" — membingungkan karena tidak menyebut apa
        yang harus terlihat. Diperbaiki dengan menyebut baris PASS
        persis dan arti kegagalannya di bagian Verifikasi. -->

## Verifikasi
- Kode keluar 0: jalankan `echo $?` tepat setelah langkah 2; harus `0`.
- Baris terakhir `PASS ...` berarti semua `assert` di dalam validator
  lulus, bukan hanya program selesai berjalan.

## Jika gagal
- `AssertionError: ...` — pemeriksaan gagal; pesan setelah titik dua
  menunjukkan nilai yang tidak sesuai. Perbaiki berkasnya, jangan hapus
  assert-nya.
- `No such file or directory` — path salah; cek tanggal dan nama folder
  dengan `ls ~/workspace/brio-belajar/`.
- `python3: command not found` — Python belum terpasang; pasang Python
  3.10+ dulu, lalu ulangi dari langkah 1.
