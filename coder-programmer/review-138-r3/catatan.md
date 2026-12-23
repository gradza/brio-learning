# 138 R3 — Outbox & konflik
Refleksi: (1) sync gagal -> status failed, data lokal+urutan dipertahankan, retry id sama.
(2) Konflik kabel: server ts lebih baru menang (last-write-wins) dan pengguna diberi
notifikasi, tidak ditimpa diam-diam. (3) Data ganda dicegah id operasi tetap sebagai
idempotency key; server mengabaikan kiriman ulang id yang sudah diterima.
Kuis: kirim ulang dengan ID unik yang sama sebagai idempotency key.
