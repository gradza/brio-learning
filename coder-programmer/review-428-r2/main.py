# Review 428 r2 - validasi workflow CI (GitHub Actions tidak dijalankan dari VM).
import os, yaml
DIR = os.path.dirname(os.path.abspath(__file__))
w = yaml.safe_load(open(os.path.join(DIR, ".github/workflows/ci.yml")))
on = w.get(True, w.get("on"))  # PyYAML membaca kunci `on:` sebagai boolean True
assert "pull_request" in on and on["push"]["branches"] == ["main"]
assert w["concurrency"]["cancel-in-progress"] is True
assert "github.ref" in w["concurrency"]["group"]
job = w["jobs"]["test"]
assert job["strategy"]["fail-fast"] is False
assert job["strategy"]["matrix"]["node-version"] == [18, 20]
steps = job["steps"]
cache = [s for s in steps if str(s.get("uses", "")).startswith("actions/cache")][0]
assert "hashFiles('**/package-lock.json')" in cache["with"]["key"]
up = [s for s in steps if "upload-artifact" in str(s.get("uses", ""))][0]
assert up["if"] == "always()"
print("428 r2 OK: matrix 18/20 fail-fast false, cache hash lockfile, concurrency cancel, artifact always")
