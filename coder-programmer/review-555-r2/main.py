# Docker tidak ada di VM: validasi struktural compose + uji app.py socket nyata
# ke server lokal pengganti db/cache, termasuk simulasi cache mati.
import os, socket, subprocess, sys, threading, time, urllib.request, json
here = os.path.dirname(os.path.abspath(__file__))
compose = open(os.path.join(here, "docker-compose.yml")).read()
for wajib in ["service_healthy", "pg_isready", "redis-cli", "dbdata", "backend", "frontend",
              "${POSTGRES_PASSWORD}", "./app.py:/app/app.py:ro"]:
    assert wajib in compose, wajib
assert compose.count("ports:") == 1, "hanya api publish port host"
assert "5432:5432" not in compose and "6379:6379" not in compose

def server(port, stop):
    s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("127.0.0.1", port)); s.listen(5); s.settimeout(0.2)
    while not stop.is_set():
        try:
            c, _ = s.accept(); c.close()
        except socket.timeout: pass
    s.close()

stop_db, stop_cache = threading.Event(), threading.Event()
threading.Thread(target=server, args=(15432, stop_db), daemon=True).start()
threading.Thread(target=server, args=(16379, stop_cache), daemon=True).start()
env = dict(os.environ, DB_HOST="127.0.0.1", DB_PORT="15432", CACHE_HOST="127.0.0.1", CACHE_PORT="16379")
# app.py port 8000 tetap; jalankan salinan dengan port bebas via env tidak ada -> pakai 8000
proc = subprocess.Popen([sys.executable, os.path.join(here, "app.py")], env=env)
try:
    for _ in range(50):
        try:
            data = json.load(urllib.request.urlopen("http://127.0.0.1:8000", timeout=1)); break
        except Exception: time.sleep(0.1)
    assert data == {"db": "ok", "cache": "ok"}, data
    stop_cache.set(); time.sleep(0.4)
    data = json.load(urllib.request.urlopen("http://127.0.0.1:8000", timeout=2))
    assert data["cache"] == "gagal" and data["db"] == "ok", data
    print("555-r2 PASS struktural + socket ok/gagal (docker compose up tidak dijalankan: docker absen)")
finally:
    proc.terminate(); stop_db.set()
