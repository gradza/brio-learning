# 420 Fetch API dan Async/Await
fetch tidak reject pada 404 — wajib cek `res.ok`. Uji memakai server HTTP lokal nyata agar deterministik, bukan API publik.
Kuis: kenapa cek res.ok? Karena fetch hanya reject pada kegagalan jaringan.
