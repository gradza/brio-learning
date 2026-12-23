# 138 R2 — Offline-first outbox
Id tidak boleh diganti saat retry karena id itu idempotency key: server mengenali kiriman
ulang sebagai transaksi yang sama, bukan transaksi baru. Jika aplikasi ditutup saat status
syncing, saat dibuka lagi status itu harus dianggap belum pasti (pending/failed untuk
di-retry dengan id sama), bukan synced, karena respons server mungkin belum diterima.
Kuis: risiko retry tanpa idempotency key adalah transaksi tercatat dua kali; cegah dengan
ID unik client yang sama pada setiap retry.
