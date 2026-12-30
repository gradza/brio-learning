# 536 r3 Pipeline cuaca Open-Meteo
API nyata tanpa key, timeout+raise_for_status, raw.json, validasi .get()+errors.log, summary kategori suhu, URL invalid -> cache+peringatan tanpa traceback. Data baru bila API sukses, cache bila gagal. Kuis: 404 tidak exception otomatis; raise_for_status yang memunculkan HTTPError.
