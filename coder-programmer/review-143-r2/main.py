"""Simulasi PR lokal: branch fokus, patch tersimpan, konflik, test kasus kosong."""
import subprocess, tempfile
from pathlib import Path
def git(cwd, *a):
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
    assert r.returncode == 0, (a, r.stdout, r.stderr); return r.stdout.strip()

def sapa(nama):
    return f"Halo, {nama}!" if nama.strip() else "Halo, tamu!"  # revisi: kasus kosong
assert sapa("Brio") == "Halo, Brio!" and sapa("") == "Halo, tamu!" and sapa("  ") == "Halo, tamu!"

with tempfile.TemporaryDirectory() as d:
    git(d, "init", "-q", "-b", "main"); git(d, "config", "user.email", "[EMAIL-REDACTED]")
    git(d, "config", "user.name", "Brio")
    Path(d, "app.py").write_text("def sapa(nama):\n    return f'Halo, {nama}!'\n")
    git(d, "add", "."); git(d, "commit", "-qm", "awal")
    git(d, "checkout", "-qb", "fix/review-simulation")
    Path(d, "app.py").write_text("def sapa(nama):\n    return f'Halo, {nama}!' if nama.strip() else 'Halo, tamu!'\n")
    git(d, "commit", "-qam", "fix: tangani nama kosong")
    Path(d, "lain.txt").write_text("tidak terkait\n"); git(d, "add", ".")
    git(d, "commit", "-qm", "chore: tidak terkait")
    # Keluarkan commit tidak terkait dari branch, simpan sebagai patch dulu.
    patch = git(d, "format-patch", "-1", "HEAD", "--stdout")
    assert "tidak terkait" in patch
    git(d, "reset", "--hard", "-q", "HEAD~1")
    assert "lain.txt" not in git(d, "ls-files")
    log = git(d, "log", "--oneline")
    assert "tangani nama kosong" in log and "tidak terkait" not in log
print("143-r2 OK: branch fokus 1 commit fix, patch tersimpan, test kasus kosong lulus")
