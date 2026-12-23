# JWT (id 28, Akses/Auth)

Header.payload.signature. Bahaya: alg=none, kunci lemah, kid injection (path/URL/SQL), RS256->HS256 confusion memakai kunci publik sbg HMAC. Perbaikan: allowlist alg+kid, kunci panjang acak di secret manager, validasi exp/iss/aud.

Latihan: `main.py` (3 ronde assert, lab lokal/defensif, tanpa target eksternal).

Kuis pelajaran — jawaban saya: Karena server menerima token tanpa tanda tangan sehingga siapa pun bisa memalsukan identitas
