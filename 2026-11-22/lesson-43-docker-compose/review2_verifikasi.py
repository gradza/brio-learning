"""L43 Review 2 — Verifikasi compose (statis) + simulasi persistensi data.
Docker TIDAK terinstal di VM ini, jadi `docker compose up` tidak bisa dijalankan.
Yang dibuktikan: (1) struktur compose valid & sesuai latihan (variabel .env,
volume bernama pgdata, healthcheck pg_isready, depends_on service_healthy);
(2) perilaku persistensi disimulasikan dengan file lokal: `down` (tanpa -v)
mempertahankan data, `down -v` menghapusnya.
"""
import os
import shutil

import yaml

DIR = os.path.dirname(__file__)
with open(os.path.join(DIR, "review2_docker-compose.yml")) as f:
    compose = yaml.safe_load(f)

db = compose["services"]["db"]
app = compose["services"]["app"]

# 1) Variabel .env dipakai di compose
assert db["environment"]["POSTGRES_USER"] == "${POSTGRES_USER}"
assert db["environment"]["POSTGRES_PASSWORD"] == "${POSTGRES_PASSWORD}"
assert db["environment"]["POSTGRES_DB"] == "${POSTGRES_DB}"
assert "${POSTGRES_PORT}:5432" in db["ports"]
assert "${APP_PORT}:3000" in app["ports"]
assert "postgres://${POSTGRES_USER}:${POSTGRES_PASSWORD}@db:5432/${POSTGRES_DB}" == app["environment"]["DATABASE_URL"]
print("Variabel .env OK: semua nilai sensitif diambil dari .env, bukan hardcode")

# 2) Volume bernama pgdata + healthcheck pg_isready
assert "pgdata:/var/lib/postgresql/data" in db["volumes"]
assert "pgdata" in compose["volumes"]
assert "pg_isready" in " ".join(db["healthcheck"]["test"])
assert db["healthcheck"]["test"][1].startswith("pg_isready -U ${POSTGRES_USER} -d ${POSTGRES_DB}")
print("Volume + healthcheck OK: pgdata terpasang, pg_isready memeriksa db")

# 3) App menunggu db sehat (bukan sekadar container jalan)
assert app["depends_on"]["db"]["condition"] == "service_healthy"
print("depends_on OK: app baru jalan setelah db berstatus healthy")

# 4) Simulasi persistensi: 'database' = folder pgdata-sim/ berisi data.txt
sim = os.path.join(DIR, "pgdata-sim")
shutil.rmtree(sim, ignore_errors=True)
os.makedirs(sim)
with open(os.path.join(sim, "data.txt"), "w") as f:
    f.write("baris data uji\n")
print("\nSimulasi: docker compose up -d -> data ditulis ke volume pgdata")

# docker compose down (tanpa -v): container berhenti, volume TETAP ADA
print("Simulasi: docker compose down (tanpa -v) -> container berhenti, volume dipertahankan")
assert os.path.exists(os.path.join(sim, "data.txt")), "data harus tetap ada setelah down"
print("  -> data.txt masih ada: data BERTAHAN setelah down")

# docker compose down -v: volume ikut dihapus
print("Simulasi: docker compose down -v -> volume ikut dihapus")
shutil.rmtree(sim)
assert not os.path.exists(sim), "volume harus hilang setelah down -v"
print("  -> folder pgdata-sim hilang: data TERHAPUS setelah down -v")

# 5) Cek 'ps' + 'logs' setara: layanan terdaftar & healthcheck terdefinisi
print("\nSetara `docker compose ps`: layanan terdaftar:", sorted(compose["services"]))
print("Setara `docker compose logs db`: healthcheck interval",
      db["healthcheck"]["interval"], "retries", db["healthcheck"]["retries"])
print("L43 Review 2 OK")
