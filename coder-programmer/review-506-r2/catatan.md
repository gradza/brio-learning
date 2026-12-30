# Review 506 Ronde 2 — Arsitektur Mobile Offline-First

ReviewId: 369. Skema di `main.py` (sqlite3 stdlib, benar-benar dijalankan):
customers(local_id, server_id, name), orders(local_id, customer_local_id,
qty, status), outbox(operation_id, seq, kind, payload, depends_on, status,
retries).

Langkah simulasi yang terbukti oleh assert:
1. op-o1 bergantung pada op-c1; pesanan dikirim hanya setelah pelanggan
   sukses dan payload diganti dari ID lokal ke ID server.
2. Edit qty dua kali sebelum sync digabung ke payload operasi create yang
   sama (operation_id dipertahankan) karena pesanan belum pernah sampai
   server; bila sudah terkirim, edit menjadi operasi update berurutan.
3. Timeout setelah server menyimpan: retry memakai operation_id yang sama,
   server mengembalikan hasil pertama, jumlah pesanan tetap satu.
4. Stok berubah: pesanan ditandai `conflict`, data lokal dipertahankan.
   Pilihan resolusi untuk pengguna: (a) terima qty sebesar stok tersedia,
   (b) ubah qty manual lalu kirim ulang sebagai operasi baru, (c) batalkan
   pesanan secara eksplisit. Tidak ada penghapusan diam-diam.

Retry/backoff: 1,2,4,8,... detik, maks 300 detik (produksi tambah jitter);
konflik bisnis tidak di-retry otomatis. Operasi dihapus dari outbox hanya
setelah ack server diterima (atau resolusi konflik selesai), bukan saat
request dikirim.

## Kuis
Jawaban saya: opsi ke-3 — operation_id/idempotency key yang sama pada retry,
server mengenali duplikat dan mengembalikan hasil operasi pertama. Alasan:
menghapus outbox sebelum ack menghilangkan jejak, operation_id baru membuat
server menganggapnya operasi berbeda (pesanan ganda), mengunci aplikasi
menghancurkan manfaat offline-first.
