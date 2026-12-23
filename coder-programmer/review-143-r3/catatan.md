# 143 R3 — Review PR sendiri sebagai maintainer
Adaptasi jujur: repo lokal, PR draft tidak dibuka ke repo orang lain. Deskripsi PR:
Masalah: bagi(a,0) meledak ZeroDivisionError tak jelas. Ringkasan: ValueError eksplisit.
Pengujian: bagi(6,3)=2 dan bagi(1,0) ValueError, lulus (main.py). Risiko: pemanggil yang
menangkap ZeroDivisionError perlu menyesuaikan. Audit diff: hanya app.py, judul jelas,
branch hasil rebase tidak tertinggal main.
Kuis: rebase ke main terbaru, selesaikan konflik, perbaiki test gagal, uji lokal, push
branch PR sama, balas maintainer.
