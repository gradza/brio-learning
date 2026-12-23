# Panduan diagnosis: program Python tidak berjalan
Gejala persis: menjalankan `python3 main.py`, diharapkan mencetak hasil, yang terjadi
`ModuleNotFoundError: No module named 'requests'`. (Solusi tidak ditulis di gejala.)
| Pertanyaan pemandu | Cara memeriksa | Petunjuk berikutnya |
|---|---|---|
| Apakah error menyebut modul yang hilang? | Baca baris terakhir traceback | Jika ya, lanjut ke baris 2; jika tidak, catat jenis errornya |
| Apakah modul terpasang di Python yang sama? | `python3 -m pip show requests` | Jika kosong, dugaan: belum terpasang / venv salah |
| Apakah venv aktif sama dengan yang dipakai menjalankan? | `which python3` dan `python3 -c "import sys; print(sys.executable)"` | Jika beda, aktifkan venv proyek lalu uji lagi |
Berhasil jika: `python3 main.py` mencetak hasil tanpa traceback.
Jika masih gagal: periksa `python3 -m pip list` dan nama modul di requirements.
Catatan revisi: pertanyaan awal "sudah install belum?" ambigu -> diganti pertanyaan baris 2
yang bisa dijawab dari output pip show.
