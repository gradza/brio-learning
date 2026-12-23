# Review 428 r3 - validasi workflow (GitHub Actions tidak dijalankan dari VM).
import os, yaml
DIR = os.path.dirname(os.path.abspath(__file__))
w = yaml.safe_load(open(os.path.join(DIR, ".github/workflows/ci.yml")))
assert set(w["jobs"]) == {"lint", "test"}
assert "needs" not in w["jobs"]["lint"] and "needs" not in w["jobs"]["test"]  # paralel
t = w["jobs"]["test"]
assert t["strategy"]["matrix"]["node-version"] == [18, 20]
assert t["strategy"]["fail-fast"] is False
cache = [s for s in t["steps"] if "actions/cache" in str(s.get("uses", ""))][0]
assert "hashFiles('**/package-lock.json')" in cache["with"]["key"]
assert w["concurrency"]["cancel-in-progress"] is True
up = [s for s in t["steps"] if "upload-artifact" in str(s.get("uses", ""))][0]
assert up["if"] == "failure()" and up["with"]["retention-days"] == 7
print("428 r3 OK: lint+test paralel, matrix 18/20, cache hash, artifact hanya saat gagal (7 hari)")
print("Artifact muncul hanya bila job test gagal; run hijau tidak mengunggah apa pun.")
