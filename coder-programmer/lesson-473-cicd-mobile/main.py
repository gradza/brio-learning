"""473 CI/CD mobile: validasi workflow YAML (parse sederhana) + simulasi gate pipeline.
Pengganti jujur: tidak ada runner CI/flutter; YAML divalidasi tekstual-struktural
dan logika gate disimulasikan, bukan menjalankan GitHub Actions."""
from pathlib import Path
y = (Path(__file__).parent / "workflow.yml").read_text()
for wajib in ("flutter analyze", "flutter test", "secrets.KEYSTORE_PASSWORD",
              "pull_request", "runs-on:"):
    assert wajib in y, f"workflow harus memuat {wajib}"
assert all("secrets." in b for b in y.splitlines() if "PASSWORD:" in b or "KEY_ALIAS:" in b), "secret harus dari secrets, bukan hardcode"
# Urutan: analyze & test sebelum build rilis
assert y.index("flutter analyze") < y.index("flutter build")
assert y.index("flutter test") < y.index("flutter build")

def pipeline(analyze_ok, test_ok):
    if not analyze_ok:
        return "blocked: analyze gagal"
    if not test_ok:
        return "blocked: test gagal, merge ditolak"
    return "merge boleh + build rilis"
assert pipeline(True, False).startswith("blocked"), "test gagal harus memblokir merge"
assert pipeline(False, True).startswith("blocked")
assert pipeline(True, True).startswith("merge boleh")
print("OK 473: workflow analyze+test+secret signing valid; simulasi gate memblokir merge saat test gagal")
