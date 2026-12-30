import os
here = os.path.dirname(os.path.abspath(__file__))
y = open(os.path.join(here, "docker-compose.yml")).read()
for wajib in ["service_healthy", "pg_isready", "interval: 5s", "timeout: 3s", "retries: 5",
              "redis:alpine", 'profiles: ["tools"]', "8081:8080", "${POSTGRES_PASSWORD}"]:
    assert wajib in y, wajib
assert "password:" not in y.lower().replace("postgres_password", ""), "tanpa password hardcoded"
assert y.count("ports:") == 2, "app+adminer saja; cache/db tanpa port host"
assert ".env" in open(os.path.join(here, ".gitignore")).read()
assert all(line.endswith("=") for line in open(os.path.join(here, ".env.example")).read().splitlines())
print("555-r3 PASS struktural (docker absen, compose up/profile tidak dibuktikan)")
