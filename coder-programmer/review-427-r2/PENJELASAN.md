# Mengapa web menemukan db dan cache lewat nama service
Compose membuat DNS internal di network bersama: nama service (db, cache)
terdaftar sebagai hostname yang menunjuk IP container-nya, jadi web cukup
memakai db:5432 / cache:6379, bukan localhost (localhost di dalam container
web adalah container web itu sendiri). Karena db/cache hanya di network
backend internal dan tanpa ports, host tidak bisa menjangkau 5432/6379,
sedangkan web yang terhubung ke frontend+backend bisa menjangkau keduanya
dan tetap melayani host lewat 8080:80.
Catatan jujur: docker tidak tersedia di VM ini, jadi `docker compose up`
tidak dijalankan; struktur divalidasi parser YAML + assert di main.py.
