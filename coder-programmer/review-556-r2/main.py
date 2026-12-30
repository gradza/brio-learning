# GitHub Actions tidak dijalankan (tanpa push): validasi struktural workflow.
# Cache key memuat hash lockfile agar dependensi berubah -> cache lama tidak
# dipakai diam-diam; lock sama -> cache hit cepat.
import os
y = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ci.yml")).read()
for wajib in ["lint:", "test:", "fail-fast: false", 'python-version: ["3.11", "3.12"]',
              "hashFiles('**/requirements.txt')", "cancel-in-progress: true",
              "if: failure()", "upload-artifact"]:
    assert wajib in y, wajib
assert "needs:" not in y, "lint dan test paralel tanpa needs"
print("556-r2 PASS struktural (run Actions nyata tidak dibuktikan)")
