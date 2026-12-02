# L38 Review 2 — roles + refresh token + blacklist.
# Akun dummy: admin/admin123 (role admin), user/user123 (role user).
# Access token 5 menit, refresh token 1 hari (type 'refresh'). GET /profil semua
# role; GET /admin hanya admin. POST /refresh menukar refresh token dengan access
# token baru; POST /logout memasukkan access token ke blacklist (Set).
# Tes (review2_test.js, setara curl): user /admin=403, admin /admin=200;
# token lama setelah logout=401; refresh menghasilkan token baru yang berfungsi;
# payload diubah=401; refresh token sebagai access token=401.
# Kuis Review 2: token curian tetap berfungsi karena JWT stateless — server tidak
# memeriksa apa-apa selain tanda tangan + kadaluarsa, maka perlu masa berlaku
# pendek + blacklist/logout (jawaban benar).

# L38 Review 2 — pelajaran tambahan: token hasil refresh sempat 401 karena token
# baru IDENTIK dengan token lama yang di-blacklist (payload + exp sama, dibuat
# dalam detik yang sama). Perbaikan: claim jti (UUID unik) di tiap token — token
# yang berbeda detiknya pun kini selalu berbeda.

# L38 Review 3 — logout MEREVOKASI refresh token (beda dari ronde 2 yang hanya
# mem-blacklist access token). Access 5 menit, refresh 1 hari; /admin hanya admin
# (user biasa 403); token tidak valid 401; refresh -> access baru berfungsi;
# setelah logout, refresh token lama DITOLAK (401) dan access token lama 401.
# Kuis Review 3: pengguna aktif tapi token 15 menit kedaluwarsa -> gunakan refresh
# token yang disimpan aman untuk meminta access token baru (jawaban benar).
