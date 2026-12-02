# L43 — Docker Compose (DevOps & Cloud)
# Ringkasan materi: satu file docker-compose.yml mendeskripsikan seluruh sistem
# (service, image, port, env, volume, depends_on). Compose membuat network agar
# service saling terhubung lewat nama service. `docker compose up` menjalankan semua,
# `logs` melihat log gabungan, `down` mematikan; volume membuat data bertahan.
# Latihan (docker-compose.yml + r1_app.js + r1_verifikasi.py): app Node + Postgres 16
# + Redis 7, port 3000, depends_on db+redis, volume db-data.
# Batasan jujur: Docker TIDAK terpasang di VM — tidak ada container sungguhan.
# Yang dibuktikan nyata: YAML valid (3 service, port, depends_on, volume) + aplikasi
# berjalan sebagai proses lokal dengan env Compose dan benar-benar menulis ke database
# (sqlite file sebagai pengganti Postgres; kunjungan tercatat 1 lalu 2).
# Kuis Space: perintah menjalankan semua service = docker compose up (jawaban benar).

# L43 Review 2 — Compose dengan .env, volume bernama, healthcheck, depends_on.
# File review2_docker-compose.yml + .env (nilai DUMMY lokal, bukan kredensial
# produksi). db: postgres:16-alpine dengan volume pgdata + healthcheck pg_isready;
# app menunggu db healthy (depends_on condition: service_healthy) lalu memakai
# DATABASE_URL dari .env.
# Verifikasi (review2_verifikasi.py): struktur YAML valid + semua poin latihan
# terpenuhi; persistensi disimulasikan dengan file lokal: `down` (tanpa -v)
# mempertahankan data, `down -v` menghapus volume beserta datanya.
# Batasan jujur: Docker TIDAK terpasang di VM — compose tidak dijalankan sungguhan;
# dibuktikan lewat validasi YAML + simulasi perilaku volume.
# Kuis Review 2: dua layanan berkomunikasi lewat jaringan bersama + DNS internal
# berdasarkan nama layanan (app memakai host `db`) (jawaban benar).

# L43 Review 3 — Compose tangguh (app + Postgres + Redis).
# .env untuk semua kredensial (tidak ada password hardcode di YAML); healthcheck
# pg_isready + redis-cli ping; app menunggu keduanya healthy; named volume
# postgres_data + redis_data; custom network app-network. Persistensi
# disimulasikan: down (tanpa -v) -> 1 baris Postgres + 1 key Redis bertahan;
# down -v -> keduanya hilang. Kesimpulan: depends_on biasa hanya menunggu
# container jalan, healthcheck menunggu service SIAP menerima koneksi.
# Kuis Review 3: host `db` berhasil karena Compose membuat network bersama dan
# nama service menjadi hostname yang bisa di-resolve (jawaban benar).
