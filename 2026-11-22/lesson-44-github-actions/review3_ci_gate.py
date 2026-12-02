"""L44 ronde 3 — gerbang merge PR (simulasi Branch Protection + tab Checks).
Menjalankan kedua job CI (test + lint) seperti yang dilakukan GitHub Actions,
lalu memutuskan: bila ada job MERAH, merge DIBLOKIR (exit 1); bila keduanya
HIJAU, merge DIIZINKAN (exit 0). Di GitHub sungguhan ini ditegakkan oleh
Branch Protection (required status checks); di VM ini ditegakkan script ini.
"""
import os
import subprocess
import sys

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "r1_repo")

def job(nama, cmd):
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, shell=True)
    status = "HIJAU" if r.returncode == 0 else "MERAH"
    print(f"job {nama}: {status}")
    return r.returncode == 0

def main():
    print("=== Checks PR fitur/tambah-fungsi ===")
    test_ok = job("test", "npm test")
    lint_ok = job("lint", "npm run lint")
    if test_ok and lint_ok:
        print("KEPUTUSAN: kedua job HIJAU — merge DIIZINKAN")
        return 0
    gagal = [n for n, ok in (("test", test_ok), ("lint", lint_ok)) if not ok]
    print(f"KEPUTUSAN: job {', '.join(gagal)} MERAH — merge DIBLOKIR, perbaiki dulu")
    return 1

if __name__ == "__main__":
    sys.exit(main())
