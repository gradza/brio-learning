# GraphQL (id 29, API Modern)

Introspection membocorkan skema+field sensitif; batching memudahkan enumerasi/bypass rate limit; otorisasi harus per-field di resolver. Perbaikan: introspection off di prod, batas depth/complexity/batch, persisted query, rate limit per user.

Latihan: `main.py` (3 ronde assert, lab lokal/defensif, tanpa target eksternal).

Kuis pelajaran — jawaban saya: Membocorkan seluruh skema, tipe, dan field sensitif sehingga penyerang bisa memetakan otorisasi per-field
