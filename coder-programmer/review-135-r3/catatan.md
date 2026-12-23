# Review 135 ronde 3 — API katalog kursus
201 dibuat; 400 body PATCH kosong; 404 id tak ada; 409 konflik judul duplikat; 422 validasi skema/query. Filter dulu, baru offset/limit. exclude_unset: PATCH sebagian tak menimpa field lain.
FastAPI tak terinstal: kontrak sama via stdlib, tidak diklaim /docs.
Kuis: rute /produk/{id:int} didefinisikan dulu -> 'terbaru' divalidasi sebagai int -> 422, handler statis tak dicoba.
