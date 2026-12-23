# HTTP untuk Hunter (id 33)

Request line/status line, header kaya petunjuk (Host, Cookie, Authorization, Origin; Set-Cookie, Location, HSTS, CSP). Cookie aman: HttpOnly (anti baca JS/XSS), Secure (HTTPS saja), SameSite Lax/Strict, Path=/. Sesi: id acak panjang, rotasi sesudah login (anti fixation), invalidasi server-side saat logout. Uji lab: hapus cookie -> halaman privat harus ditolak.

Latihan: `main.py` 3 ronde assert, lab lokal/defensif, tanpa target eksternal.
