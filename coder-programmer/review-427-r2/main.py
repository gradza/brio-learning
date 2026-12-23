# Review 427 r2 - validasi struktur compose (docker tidak tersedia di VM).
import os, yaml
DIR = os.path.dirname(os.path.abspath(__file__))
c = yaml.safe_load(open(os.path.join(DIR, "docker-compose.yml")))
s = c["services"]
assert s["web"]["ports"] == ["8080:80"]
assert "ports" not in s["db"] and "ports" not in s["cache"]  # tidak diekspos ke host
assert set(s["web"]["networks"]) == {"frontend", "backend"}
assert s["db"]["networks"] == ["backend"] and s["cache"]["networks"] == ["backend"]
assert c["networks"]["backend"]["internal"] is True
assert "pg_isready" in str(s["db"]["healthcheck"]["test"])
assert "redis-cli" in str(s["cache"]["healthcheck"]["test"])
assert s["web"]["depends_on"]["db"]["condition"] == "service_healthy"
assert s["web"]["depends_on"]["cache"]["condition"] == "service_healthy"
assert s["web"]["restart"] == "unless-stopped"
assert "${POSTGRES_PASSWORD}" in s["db"]["environment"]["POSTGRES_PASSWORD"]
assert ".env" in open(os.path.join(DIR, ".gitignore")).read()
assert "ganti" in open(os.path.join(DIR, ".env.example")).read()
assert os.path.exists(os.path.join(DIR, "site", "index.html"))
print("427 r2 OK: hanya web ekspos 8080, backend internal, healthcheck+depends_on sehat")
