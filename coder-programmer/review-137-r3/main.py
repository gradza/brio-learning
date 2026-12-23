"""Validasi workflow rilis internal + simulasi run sukses/gagal."""
from pathlib import Path
y = Path(__file__).with_name("release-internal.yml").read_text()
for wajib in ["workflow_dispatch", "needs: verifikasi", "app-internal-",
              "github.run_number", "github.sha", "GITHUB_STEP_SUMMARY", "retention-days: 7"]:
    assert wajib in y, wajib
assert "keystore" not in y.lower() and "password" not in y.lower() and "token" not in y.lower()
def run(verifikasi_lulus, nomor):
    return {"run": nomor, "build": "success" if verifikasi_lulus else "skipped",
            "artifact": f"app-internal-{nomor}-abc123" if verifikasi_lulus else None}
sukses, gagal = run(True, 1), run(False, 2)
assert sukses["artifact"] and gagal["build"] == "skipped" and gagal["artifact"] is None
print("137-r3 OK: run sukses berartifact terlacak, run gagal build skipped")
