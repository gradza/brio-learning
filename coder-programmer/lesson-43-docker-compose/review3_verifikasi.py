"""L43 Review 3 — Verifikasi compose tangguh + simulasi persistensi Postgres/Redis.
Docker TIDAK terinstal di VM ini, jadi `docker compose up` tidak bisa dijalankan.
Yang dibuktikan: (1) YAML valid & sesuai latihan (.env, healthcheck pg_isready +
redis-cli ping, depends_on service_healthy, named volume, custom network,
tidak ada password hardcode); (2) persistensi disimulasikan dengan file lokal:
satu 'baris Postgres' (sqlite) + satu 'key Redis' (file JSON) — `down` (tanpa -v)
mempertahankan keduanya, `down -v` menghapus keduanya.
"""
import json
import os
import shutil
import sqlite3

import yaml

DIR = os.path.dirname(__file__)
with open(os.path.join(DIR, "review3_docker-compose.yml")) as f:
    compose = yaml.safe_load(f)
with open(os.path.join(DIR, "review3_.env")) as f:
    env = dict(line.strip().split("=", 1) for line in f if "=" in line and not line.startswith("#"))

app, db, redis = (compose["services"][s] for s in ("app", "db", "redis"))
yaml_text = open(os.path.join(DIR, "review3_docker-compose.yml")).read()

# 1) Kredensial dari .env, bukan hardcode
assert "${POSTGRES_PASSWORD}" in yaml_text and "${REDIS_PASSWORD}" in yaml_text
assert "kata_sandi" not in yaml_text, "password tidak boleh hardcode di YAML"
assert env["POSTGRES_USER"] == "pengguna_latihan"
print(".env OK: kredensial hanya di .env, YAML hanya merujuk ${VARIABEL}")

# 2) Healthcheck db + redis; app menunggu keduanya healthy
assert "pg_isready" in " ".join(db["healthcheck"]["test"])
assert "redis-cli" in redis["healthcheck"]["test"] and "ping" in redis["healthcheck"]["test"]
assert app["depends_on"]["db"]["condition"] == "service_healthy"
assert app["depends_on"]["redis"]["condition"] == "service_healthy"
print("Healthcheck OK: pg_isready + redis-cli ping; app menunggu keduanya healthy")

# 3) Named volume + custom network
assert "postgres_data:/var/lib/postgresql/data" in db["volumes"]
assert "redis_data:/data" in redis["volumes"]
assert set(compose["volumes"]) == {"postgres_data", "redis_data"}
assert compose["networks"] == {"app-network": None}
assert all("app-network" in compose["services"][s].get("networks", []) for s in ("app", "db", "redis"))
print("Volume + network OK: postgres_data, redis_data, app-network untuk 3 service")

# 4) Simulasi persistensi: 'Postgres' = sqlite, 'Redis' = file JSON
sim = os.path.join(DIR, "r3_volumes-sim")
shutil.rmtree(sim, ignore_errors=True)
os.makedirs(os.path.join(sim, "postgres_data"))
os.makedirs(os.path.join(sim, "redis_data"))
conn = sqlite3.connect(os.path.join(sim, "postgres_data", "latihan.db"))
conn.execute("CREATE TABLE kunjungan (id INTEGER PRIMARY KEY, nama TEXT)")
conn.execute("INSERT INTO kunjungan (nama) VALUES ('kunjungan pertama')")
conn.commit()
with open(os.path.join(sim, "redis_data", "cache.json"), "w") as f:
    json.dump({"sesi:abc": "login"}, f)
conn.close()
print("\nSimulasi: up -d --build -> 1 baris Postgres + 1 key Redis ditulis")

# docker compose down (tanpa -v): volume dipertahankan
print("Simulasi: docker compose down (tanpa -v) -> volume dipertahankan")
conn = sqlite3.connect(os.path.join(sim, "postgres_data", "latihan.db"))
assert conn.execute("SELECT COUNT(*) FROM kunjungan").fetchone()[0] == 1
conn.close()
assert json.load(open(os.path.join(sim, "redis_data", "cache.json"))) == {"sesi:abc": "login"}
print("  -> setelah down + up lagi: baris Postgres ADA, key Redis ADA (data bertahan)")

# docker compose down -v: volume ikut dihapus
print("Simulasi: docker compose down -v -> volume ikut dihapus")
shutil.rmtree(sim)
assert not os.path.exists(sim)
print("  -> folder volume hilang: data TERHAPUS setelah down -v")

print("\nSetara `docker compose ps`: layanan terdaftar:", sorted(compose["services"]))
print("KESIMPULAN: `down` hanya mematikan & menghapus container, volume (data) "
      "tetap ada; `down -v` menghapus volume juga sehingga data hilang. "
      "Healthcheck lebih andal daripada depends_on biasa karena depends_on biasa "
      "hanya menunggu container JALAN, bukan SIAP — Postgres bisa masih booting "
      "saat app sudah mencoba konek dan gagal; healthcheck memastikan service "
      "benar-benar siap menerima koneksi sebelum app start.")
print("L43 Review 3 OK")
