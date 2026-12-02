# L39 — Virtualenv, pip, dan Manajemen Paket (Python & Data)
# Ringkasan materi: tiap proyek punya dependensi+versi sendiri; virtualenv mengisolasi
# agar proyek tidak saling merusak. python -m venv venv -> aktifkan (source venv/bin/
# activate) -> pip install -> pip freeze > requirements.txt -> pip install -r
# requirements.txt untuk membangun ulang. Jangan commit folder venv (masuk .gitignore).
# Latihan: proyek di folder ini — venv dibuat, requests dipasang, r1_ambil_pengguna.py
# mengambil pengguna 1 dari jsonplaceholder (Leanne Graham), requirements.txt dibuat,
# venv dihapus lalu dibangun ulang dari requirements.txt dan script dijalankan lagi.
# Bukti langkah ada di r1_langkah.sh (log perintah + output) dan requirements.txt.
# Kuis Space: perintah membuat venv = python -m venv venv (jawaban benar).

# L39 Review 2 — Dua proyek, dua versi requests.
# proyek-lama: requests 2.28.2; proyek-baru: requests 2.32.3; masing-masing venv
# + requirements.txt + cek_versi.py (interpreter, versi, lokasi instalasi).
# Venv proyek-lama dihapus lalu dibangun ulang dari requirements.txt -> kembali
# 2.28.2; proyek-baru tetap 2.32.3. Bukti: requirements.txt cukup untuk
# mereproduksi lingkungan. Log lengkap: r2_langkah.log.
# Kesimpulan: satu venv per proyek itu wajib — tanpa venv, dua proyek yang butuh
# versi library berbeda tidak bisa hidup berdampingan di satu Python; dengan venv
# + requirements.txt, lingkungan tiap proyek terisolasi dan dapat dibangun ulang
# kapan saja dari file yang sama.
# Kuis Review 2: pisahkan venv per proyek (jawaban benar).

# L39 Review 3 — Isolasi venv dengan konflik versi (proyek-isolasi/).
# proyek-a: requests 2.28.2; proyek-b: requests 2.31.0 — interpreter + versi +
# lokasi berbeda di komputer yang sama (pip show membuktikan). pip freeze di
# proyek-a -> requirements.txt; hapus venv-a, buat venv-baru, pip install -r
# requirements.txt -> kembali 2.28.2. .gitignore: venv-a/, venv-baru/, __pycache__/.
# Kesimpulan: bila dua proyek dipaksa satu venv yang sama, hanya satu versi yang
# bisa terpasang — proyek lain akan rusak atau berperilaku salah; venv terpisah
# per proyek adalah satu-satunya cara aman.
# Kuis Review 3: folder venv tidak portabel (path absolut + binary spesifik
# sistem asal); kirim hanya kode + requirements.txt, buat venv baru di tujuan
# (jawaban benar).
