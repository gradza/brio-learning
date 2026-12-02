# L69 Kuis Ronde 1 (Space)
Q: Arti TTL?
A: Batas waktu data cache sebelum dianggap kedaluwarsa.
Verifikasi: ronde1-test.js — setelah 5,2 detik, /produk/1 kembali diambil dari DB,
bukan cache. BENAR. SUBSTITUSI: redis-server tidak terinstal; cache in-memory Map+TTL.
