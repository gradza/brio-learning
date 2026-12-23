# Review 427 r3 - validasi compose + uji endpoint lokal (docker tidak tersedia).
import os, sys, threading, urllib.request, yaml
DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIR)
c = yaml.safe_load(open(os.path.join(DIR, "compose.yaml")))
s = c["services"]
assert s["web"]["ports"] == ["8080:8080"] and "ports" not in s["db"]
assert "@db:5432/" in s["web"]["environment"]["DATABASE_URL"]
assert "${POSTGRES_PASSWORD}" in s["web"]["environment"]["DATABASE_URL"]
assert s["web"]["depends_on"]["db"]["condition"] == "service_healthy"
assert "pg_isready" in str(s["db"]["healthcheck"]["test"])
assert s["db"]["volumes"] == ["db-data:/var/lib/postgresql/data"]
assert "db-data" in c["volumes"]
assert s["adminer"]["profiles"] == ["debug"] and s["adminer"]["ports"] == ["8081:8080"]
# endpoint nyata dijalankan lokal; db tidak ada -> status jujur "tidak terjangkau"
os.environ["DATABASE_URL"] = "postgres://app:x@127.0.0.1:1/app"
import app as webapp
from http.server import HTTPServer
srv = HTTPServer(("127.0.0.1", 0), webapp.Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
body = urllib.request.urlopen(f"http://127.0.0.1:{srv.server_port}/", timeout=5).read().decode()
srv.shutdown()
assert body.startswith("status: database 127.0.0.1:1 tidak terjangkau"), body
print("427 r3 OK:", body)
print("db tanpa ports tetap dijangkau web/adminer lewat DNS service di network")
print("Compose yang sama; ports hanya mengatur akses dari host, bukan antar-service.")
