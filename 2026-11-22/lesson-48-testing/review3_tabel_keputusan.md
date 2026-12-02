# L48 Review 3 — Tabel keputusan pendaftaran akun baru.
# Untuk tiap kasus: level pengujian paling tepat + alasan satu kalimat.
#
# | Kasus | Level | Alasan |
# |---|---|---|
# | (a) Email tidak valid | Unit | Validasi email adalah fungsi murni tanpa I/O — tercepat dan termurah diuji di unit test. |
# | (b) Password < 8 karakter | Unit | Aturan panjang password adalah logika murni — unit test cukup, tanpa DB/browser. |
# | (c) Email sudah terdaftar | Integration | Butuh database sungguhan untuk membuktikan pengecekan duplikat bekerja. |
# | (d) Data gagal tersimpan di DB | Integration | Kegagalan tulis hanya bisa dibuktikan lewat interaksi nyata dengan database. |
# | (e) Email konfirmasi tidak terkirim | Integration | Butuh mailer (dipalsukan) + alur pendaftaran untuk membuktikan kegagalan dilaporkan dengan benar. |
#
# Yang TIDAK diuji lewat E2E: semua kasus di atas — E2E hanya untuk 1 jalur
# bahagia, karena E2E lambat, rapuh, dan gagalnya sulit dilacak; menahan kasus
# di level bawah membuat suite cepat dan stabil.
