"""468 Arsitektur frontend modular: uji nyata dengan node (tersedia) + cek pemisahan lapisan."""
import subprocess
from pathlib import Path
d = Path(__file__).parent
api, fmt, ui = (d/"api.js").read_text(), (d/"format.js").read_text(), (d/"ui.js").read_text()
assert "fetchFn" in api and "fetch(" not in fmt and "fetch(" not in ui and "fetchFn" not in ui, "hanya lapisan data yang fetch"
assert "document" not in fmt and "document" not in api, "format/api bebas DOM"
assert "rupiah" in ui, "UI memakai lapisan format"
r = subprocess.run(["node", "uji.mjs"], cwd=d, capture_output=True, text=True)
print(r.stdout.strip()); print(r.stderr.strip())
assert r.returncode == 0, "uji node harus lulus"
print("OK 468: api/format/ui terpisah, perilaku sama diuji node dengan fetch mock")
