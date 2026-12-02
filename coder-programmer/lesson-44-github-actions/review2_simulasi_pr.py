"""L44 ronde 2 — verifikasi alur PR branch fitur-diskon (simulasi lokal).
Memeriksa ulang hasil latihan PR: (1) branch fitur-diskon ada dengan 3 commit,
(2) merge commit ke main ada, (3) ci.yml memicu push DAN pull_request ke main,
(4) npm test di main hijau 6/6. Push ke GitHub tidak dilakukan (tanpa remote).
"""
import os
import subprocess
import sys

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "r1_repo")

def git(*args):
    r = subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True)
    return r.stdout.strip()

def main():
    log = git("log", "--oneline", "--graph", "-5")
    assert "fitur-diskon" in git("branch", "--list", "fitur-diskon"), "branch fitur-diskon hilang"
    assert "Merge PR fitur-diskon" in log, "merge commit PR tidak ditemukan"
    assert "8105de0" in log and "cf30d03" in log and "a7d20e3" in log, "3 commit PR tidak lengkap"
    print("1) Branch + 3 commit + merge commit PR: OK")
    yml = open(os.path.join(REPO, ".github", "workflows", "ci.yml"), encoding="utf-8").read()
    assert "push:" in yml and "pull_request:" in yml, "ci.yml tidak memicu push + PR"
    print("2) ci.yml memicu push DAN pull_request ke main: OK (sudah begitu sejak ronde 1)")
    r = subprocess.run(["npm", "test"], cwd=REPO, capture_output=True, text=True)
    assert r.returncode == 0 and "pass 6" in r.stdout and "fail 0" in r.stdout, "npm test tidak hijau 6/6"
    print("3) npm test di main setelah merge: 6/6 HIJAU")
    print("\nL44 ronde 2 OK: PR merah (1 gagal) -> diperbaiki -> hijau -> merge ke main")

if __name__ == "__main__":
    main()
