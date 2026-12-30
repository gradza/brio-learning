# 550 Session vs JWT

## Konsep (kata sendiri)
Session: server simpan, bisa dicabut, cookie HttpOnly/Secure/SameSite. JWT: bertanda tangan, payload hanya base64 (terbaca, terbukti di uji), perubahan merusak signature; umur pendek 15 menit, hash password PBKDF2 (produksi: bcrypt/Argon2), jangan simpan sandi asli di token.

## Refleksi
Menulis HS256 manual memperjelas struktur header.payload.signature.

## Kuis
Payload JWT: dapat dibaca, tetapi perubahan akan merusak tanda tangan (opsi indeks 1).

## Catatan jujur
JWT manual stdlib, bukan jsonwebtoken/endpoint HTTP sungguhan. Tanpa commit GitHub.
