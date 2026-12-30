# 565 Validasi Input & Error Handling
## Konsep
Semua data klien bisa dimanipulasi; validasi frontend hanya kenyamanan, penentu di server: keberadaan, tipe, rentang, format, panjang. Status: 400 input salah, 404 tak ditemukan, 409 konflik, 500 server. Pesan membantu perbaiki input tanpa membocorkan SQL/stack trace (itu ke log server). Pola: middleware validasi + error handler terpusat, batasi ukuran body, tolak field tak dikenal di endpoint sensitif.
## Latihan & uji
`main.js` server HTTP Node asli POST /produk (nama string 3-50, harga >0): benar 201, harga negatif 400, nama kosong 400, harga string 400 — diuji via fetch sungguhan.
## Refleksi
Jangan percaya tipe dari JSON; "18000" string harus ditolak/dikonversi eksplisit, bukan lolos diam-diam.
## Kuis
"Umur -5 saat daftar?" Jawaban: **400 Bad Request, umur tidak valid** (indeks 3) — kesalahan klien, bukan 500.
## Catatan jujur
Server Node stdlib asli (pengganti Express, konsep sama), bukan simulasi.
