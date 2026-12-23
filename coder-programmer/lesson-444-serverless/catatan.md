# 444 Serverless Idempoten
- Event bisa terkirim/di-retry lebih dari sekali (at-least-once): handler wajib idempoten via idempotency key + penyimpanan hasil.
- Cold start, batas waktu/memori, dan state di luar function (DB/queue) adalah konsekuensi model event-driven.
- Kuis: idempoten perlu karena event dapat dikirim/dicoba ulang lebih dari sekali.
