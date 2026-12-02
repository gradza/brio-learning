"""L44 — simulasi GitHub Actions secara lokal.
Meniru langkah workflow ci.yml (checkout -> setup-node -> npm ci -> npm test)
di repo lokal r1_repo: (1) jalankan test (hijau), (2) sengaja buat test gagal
(ubah tambah jadi a-b), jalankan test (merah, seperti CI gagal), (3) perbaiki,
jalankan test lagi (hijau). Push ke GitHub tidak dilakukan (tanpa remote).
"""
import os
import subprocess
import sys

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "r1_repo")

def jalan(label):
    print(f"\n=== {label} ===")
    r = subprocess.run(["npm", "test"], cwd=REPO, capture_output=True, text=True)
    print(r.stdout[-800:])
    return r.returncode

def main():
    assert jalan("1) CI pertama (npm test)") == 0
    # Sengaja buat test gagal
    p = os.path.join(REPO, "tambah.js")
    asli = open(p, encoding="utf-8").read()
    open(p, "w", encoding="utf-8").write(asli.replace("return a + b;", "return a - b;"))
    assert jalan("2) CI setelah bug disengaja (harus MERAH)") != 0
    # Perbaiki
    open(p, "w", encoding="utf-8").write(asli)
    assert jalan("3) CI setelah perbaikan (harus HIJAU)") == 0
    print("\nL44 OK: CI hijau -> merah (bug) -> hijau (perbaikan)")

if __name__ == "__main__":
    main()
