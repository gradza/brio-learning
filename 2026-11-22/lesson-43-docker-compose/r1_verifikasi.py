"""L43 — verifikasi docker-compose.yml + simulasi `docker compose up/down`.
- Cek struktur YAML (pakai yaml bila ada, kalau tidak parser sederhana berbasis
  indentasi untuk kunci yang dicek).
- Jalankan aplikasi (r1_app.js) sebagai proses lokal dengan env seperti Compose
  (DATABASE_URL, REDIS_URL), curl 2x, pastikan kunjungan_ke_db bertambah
  (aplikasi benar-benar terhubung ke database), lalu "down" (matikan proses).
"""
import os
import subprocess
import sys
import time
import urllib.request
import json

DIR = os.path.dirname(os.path.abspath(__file__))

def cek_compose():
    try:
        import yaml
        with open(os.path.join(DIR, "docker-compose.yml"), encoding="utf-8") as f:
            data = yaml.safe_load(f)
        services = data["services"]
        assert set(services) == {"app", "db", "redis"}, services.keys()
        assert services["app"]["ports"] == ["3000:3000"]
        assert "db" in services["app"]["depends_on"]
        assert services["db"]["image"] == "postgres:16"
        assert services["redis"]["image"] == "redis:7"
        assert "db-data" in data["volumes"]
        print("compose YAML valid (PyYAML): services app/db/redis, port, depends_on, volume OK")
    except ImportError:
        teks = open(os.path.join(DIR, "docker-compose.yml"), encoding="utf-8").read()
        for kunci in ["services:", "  app:", "  db:", "  redis:", "image: postgres:16",
                      "image: redis:7", "depends_on:", "db-data:", "3000:3000"]:
            assert kunci in teks, f"hilang: {kunci}"
        print("compose YAML valid (cek teks): services app/db/redis, port, depends_on, volume OK")

def main():
    cek_compose()
    env = dict(os.environ,
               DATABASE_URL="postgres://user:pass@db:5432/appdb",
               REDIS_URL="redis://redis:6379", PORT="3000")
    db_path = os.path.join(DIR, "r1_app.db")
    if os.path.exists(db_path):
        os.remove(db_path)
    proc = subprocess.Popen([sys.executable.replace("python3", "node"), "r1_app.js"],
                            cwd=DIR, env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        time.sleep(1.5)
        for i in (1, 2):
            with urllib.request.urlopen("http://127.0.0.1:3000/") as r:
                data = json.loads(r.read())
            assert data["kunjungan_ke_db"] == i, data
            print(f"curl {i}: {data}")
        print("L43 OK: compose valid, app terhubung ke database (kunjungan tercatat)")
    finally:
        proc.terminate()  # docker compose down
        proc.wait(timeout=5)
        print("compose down: proses app dimatikan")

if __name__ == "__main__":
    main()
