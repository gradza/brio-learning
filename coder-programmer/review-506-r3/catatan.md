# Review 506 Ronde 3 — Offline-First (Kurir)

ReviewId: 377. Simulator `main.py` (assert lulus):

| Operasi | Idempotency key | Status akhir | Retry | Boleh jalan? |
|---|---|---|---|---|
| Buat A | op-create-A-001 | synced (setelah retry timeout) | key sama | pertama |
| Foto A | op-photo-A-002 | synced (setelah 503) | backoff 1,2,4,8,16 dtk, maks 5x | menunggu buat A |
| Status A terkirim | op-delivered-A-003 | synced | sama | menunggu foto A |
| Hapus B | op-delete-B-004 | conflict | tidak di-retry otomatis | independen dari rantai A |

Timeout op1: server sudah menyimpan, retry dengan key yang sama
mengembalikan hasil pertama sehingga A tidak ganda. Error 503 op2 bersifat
sementara: backoff eksponensial dengan batas 5 percobaan, lalu status failed
dan ditampilkan ke pengguna untuk dicoba manual; op3 menunggu karena
dependensi. Konflik hapus-vs-ubah B: hapus ditolak karena B sudah diubah
kurir lain (versi server lebih baru). Keputusan: jangan hapus, tampilkan B
versi server beserta pemberitahuan "B diubah kurir lain, penghapusan
dibatalkan" dan pilihan menghubungi dispatcher bila memang harus dihapus.
Tidak ada data hilang diam-diam.

## Kuis
Jawaban saya: opsi ke-2 — idempotency key yang sama, server menyimpan dan
memeriksa key sebelum memproses ulang. Alasan: key baru membuat operasi
terlihat berbeda (data ganda), menghapus outbox saat timeout membuang jejak,
restart aplikasi tidak menyelesaikan apa pun.
