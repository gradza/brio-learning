# 517 r3 (reviewId 396) — Red vs Blue PATCH /profil

Satu kalimat per serangan (celah + pertahanan):
- Field terlarang `role`/`isAdmin`/`harga=0`: celahnya mass assignment bila server mengikat body langsung ke model — pertahanannya DTO allowlist hanya `nama`/`email`, field lain ditolak 400 dan data terbukti tak berubah.
- Tipe salah (`nama:123`, `email:[...]`, kosong/tanpa `@`): celahnya data korup/error 500 membocorkan detail — pertahanannya validasi tipe + rentang/panjang di server, gagal = 400 generik tanpa detail DB.
- Injection `' OR '1'='1` di filter: celahnya string-concat SQL membuat filter selalu benar dan membocorkan semua baris — pertahanannya parameterized query SQLite (`WHERE nama=?`), payload diperlakukan literal sehingga 0 baris ekstra.
- Tanpa hak (tanpa auth / user lain): celahnya IDOR mengubah profil orang lain — pertahanannya cek autentikasi 401 dan kepemilikan 403 sebelum validasi/update.

Test otomatis (main.py, ≥4): sah 200; terlarang+tipe salah 400 data utuh; injection 0 ekstra; 401/403.

## Kuis
PATCH /users/me dengan `isAdmin` membuat naik admin — benar **idx1: mass assignment, allowlist `name`/`email` saja**.
Alasan: server mengikat semua field body ke record user sehingga klien bisa menulis field privilese yang tak pernah ditampilkan UI; DTO allowlist eksplisit menutupnya (field di luar daftar ditolak/diabaikan), bukan sekadar menyembunyikan field di frontend.
