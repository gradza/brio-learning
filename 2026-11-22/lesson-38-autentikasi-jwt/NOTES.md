# L38 — Autentikasi Session dan JWT (Backend & API)
# Ringkasan materi: autentikasi = membuktikan siapa dirimu; otorisasi = apa yang
# boleh dilakukan. Session simpan bukti di server (mudah dicabut, perlu storage);
# JWT simpan data di token (header.payload.signature, diverifikasi tanpa storage).
# Signature dibuat dari header+payload+secret — isi yang diubah membuat signature
# tidak cocok. Kata sandi di-hash (bcrypt), token berumur pendek, kirim via header
# Authorization: Bearer, jangan simpan rahasia di payload.
# Latihan (r1_server.js + r1_test.js): JWT dibuat dari nol dengan crypto Node
# (HMAC-SHA256, base64url) — POST /login -> token; GET /profil pakai middleware cekLogin.
# Uji: tanpa token 401, login salah 401, token rusak (1 karakter diubah) 401,
# token benar 200 + profil. Semua assert lolos.
# Batasan jujur: implementasi manual untuk belajar (produksi pakai jsonwebtoken+bcrypt,
# secret dari env); kata sandi di sini plaintext demi latihan.
# Kuis Space: bagian JWT yang menjamin isi tidak diubah = Signature (jawaban benar).
