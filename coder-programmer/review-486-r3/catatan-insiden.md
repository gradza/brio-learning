# Catatan insiden 486 r3

Gejala metrik: GET /orders 30 request, 3x 5xx (error rate 10%), p95 310.3 ms.
Bukti trace/log: span payment.api terlambat 300.1 ms (trace-021); 3 span payment.api status error; db.query normal.
Akar masalah: layanan pembayaran lambat/gagal, bukan database.
Mitigasi: timeout+circuit breaker payment.api, retry terbatas idempoten, alert error rate >5% / p95 >500 ms.
