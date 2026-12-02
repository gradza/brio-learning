# L42 — Penyimpanan Lokal di Mobile (Mobile)
# Ringkasan materi: penyimpanan lokal membuat data bertahan setelah aplikasi ditutup.
# SharedPreferences = kunci-nilai untuk data kecil (tema, bahasa). SQLite (sqflite)
# untuk data terstruktur besar. File untuk foto/dokumen. Token/kata sandi pakai
# penyimpanan aman khusus, bukan SharedPreferences. Rencanakan sinkronisasi offline.
# Latihan (main.dart): Switch tema gelap + daftar favorit, simpan via SharedPreferences.
# Batasan jujur: Flutter/Dart TIDAK terpasang — main.dart tidak dikompilasi.
# Perilaku disimulasikan nyata di r1_simulasi.py (file JSON sebagai kunci-nilai):
# sesi 1 simpan tema gelap + 3 favorit, sesi 2 (proses baru) baca kembali — tetap ada.
# Kuis Space: penyimpanan untuk pengaturan kecil seperti tema = SharedPreferences
# (jawaban benar).
