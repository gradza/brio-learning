# Kesimpulan audit deploy (3 kalimat)

Program ini hanya siap jalan di mesin bersih bila `helper.py` dan `config.json` ikut ter-deploy bersama `app.py`, karena keduanya bukan bagian dari runtime Python. Menjalankannya dari direktori berbeda tetap berhasil karena path config dihitung dari lokasi berkas (`__file__`), bukan dari cwd. Menyembunyikan `helper.py` langsung membuktikan ketergantungan itu: interpreter gagal dengan `ModuleNotFoundError` sebelum baris logika apa pun berjalan.
