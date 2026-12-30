# 533 r3 Middleware berlapis
Logger+json global, requireApiKey POST+admin 401 JSON tanpa next, validasi 400, 404 akhir, error handler pola 4 parameter dicatat. Urutan log membuktikan eksekusi; requireApiKey setelah route tidak tercapai karena handler mengakhiri respons. Kuis: logger jalan, validasi setelah route tidak terpicu.
