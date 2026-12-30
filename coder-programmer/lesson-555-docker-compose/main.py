import pathlib, sqlite3, tempfile
here=pathlib.Path(__file__).parent
yml=(here/"docker-compose.yml").read_text()
for wajib in ["services:","app:","db:","postgres:16","db_data:/var/lib/postgresql/data",
              "service_healthy","pg_isready","@db:5432"]:
    assert wajib in yml, wajib
assert "@localhost" not in yml  # dari container app, host db adalah nama service
# Simulasi volume: data di "volume" bertahan saat "container" dibuat ulang
with tempfile.TemporaryDirectory() as td:
    vol=pathlib.Path(td)/"db_data"; vol.mkdir()
    def container_db():
        db=sqlite3.connect(vol/"data.db")
        db.execute("CREATE TABLE IF NOT EXISTS t(v TEXT)"); return db
    db=container_db(); db.execute("INSERT INTO t VALUES('tetap ada')"); db.commit(); db.close()
    db=container_db()  # container baru, volume sama
    assert db.execute("SELECT v FROM t").fetchone()[0]=="tetap ada"
print("555 OK compose valid secara struktur + volume persisten (simulasi)")
