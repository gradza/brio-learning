# Keputusan arsitektur toko (485)
Keputusan: **monolith modular dulu** (satu deploy, batas modul tegas katalog/
pesanan/pembayaran/notifikasi, komunikasi lewat antarmuka internal).
Pemicu tinjau-ulang terukur ada di main.py (skor pemisahan >= 0.65 atau
deploy mandiri modul > 4x/minggu dst). Bukan microservices sejak hari pertama.
