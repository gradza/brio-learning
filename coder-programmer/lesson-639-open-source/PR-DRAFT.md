# PR: perbaiki pesan error saat file konfigurasi kosong
Masalah: aplikasi crash dengan traceback membingungkan bila config kosong.
Perubahan: satu fungsi validasi + pesan jelas. Di luar cakupan: refactor parser.
Test: tambah kasus config kosong (gagal sebelum, lulus sesudah); suite lama tetap hijau.
Risiko: rendah, hanya jalur error.
