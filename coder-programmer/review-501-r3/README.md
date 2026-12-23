# Review 501 ronde 3 — Keamanan API dokumen

Jalankan: `python3 main.py` (stdlib saja, sqlite in-memory).

Simulasi `GET /api/documents?search=&sort=&ownerId=` dan
`PATCH /api/documents/:id` dengan 3 akun: Alice (pemilik, tim 10),
Bob (tim lain, tim 20), admin.

Matriks serangan dijalankan ke versi rentan dulu (kebocoran dicatat),
lalu ke versi aman:

1. Manipulasi `ownerId` — rentan: Bob membaca dokumen Alice; aman: `ownerId`
   klien diabaikan, identitas dari sesi.
2. Search `' OR '1'='1` — rentan: semua baris bocor; aman: parameter terikat,
   hasil kosong.
3. Sort liar (ekspresi CASE) — rentan: tereksekusi; aman: 400, sort hanya
   allowlist `terbaru`/`judul`/`terlama`.
4. PATCH `ownerId`/`isPublic`/`role` dokumen orang lain — rentan: kepemilikan
   berpindah + role jadi admin; aman: 404 generik identik dengan id tak ada.
5. PATCH field terlarang di dokumen sendiri — aman: 400, hanya
   `title`/`content` yang boleh diubah.

Query aman dibatasi dokumen sendiri atau dokumen publik tim yang sama;
admin melihat semua. Validasi tipe/panjang dan pengguna sah diuji di akhir.
