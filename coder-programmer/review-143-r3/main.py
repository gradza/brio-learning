"""Review PR sendiri: rebase ke main terbaru, diff fokus, test lulus (repo lokal)."""
import subprocess, tempfile
from pathlib import Path
def git(cwd, *a):
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
    assert r.returncode == 0, (a, r.stdout, r.stderr); return r.stdout.strip()

with tempfile.TemporaryDirectory() as d:
    git(d, "init", "-q", "-b", "main"); git(d, "config", "user.email", "[EMAIL-REDACTED]")
    git(d, "config", "user.name", "Brio")
    Path(d, "app.py").write_text("def bagi(a, b):\n    return a / b\n")
    git(d, "add", "."); git(d, "commit", "-qm", "awal")
    git(d, "checkout", "-qb", "fix/bagi-nol")
    Path(d, "app.py").write_text(
        "def bagi(a, b):\n    if b == 0:\n        raise ValueError('pembagi nol')\n    return a / b\n")
    git(d, "commit", "-qam", "fix: tolak pembagi nol")
    git(d, "checkout", "-q", "main")
    Path(d, "README.md").write_text("# Latihan\n"); git(d, "add", ".")
    git(d, "commit", "-qm", "docs: readme")
    git(d, "checkout", "-q", "fix/bagi-nol")
    git(d, "rebase", "-q", "main")  # sinkron, tanpa konflik pada simulasi ini
    diff = git(d, "diff", "main...HEAD", "--stat")
    assert "app.py" in diff and "README" not in diff  # diff fokus satu masalah
    assert git(d, "rev-list", "--count", "HEAD..main") == "0"  # tidak tertinggal main
    ns = {}; exec(Path(d, "app.py").read_text(), ns)
    assert ns["bagi"](6, 3) == 2
    try:
        ns["bagi"](1, 0); raise AssertionError("harusnya ValueError")
    except ValueError:
        pass
print("143-r3 OK: rebase bersih, diff fokus app.py, test bagi-nol lulus")
