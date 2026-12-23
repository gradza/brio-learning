"""479 r2: PR siap ditinjau di repo git lokal nyata - reproduksi gagal dulu,
branch khusus, perbaikan terkecil (<=3 file), bukti sebelum/sesudah, draf PR.
Jujur: repo lokal latihan, bukan PR GitHub sungguhan."""
import pathlib, subprocess, sys
HERE = pathlib.Path(__file__).parent
REPO = HERE / "repo-latihan"
REPO.mkdir(exist_ok=True)
def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args],
                          capture_output=True, text=True, check=True).stdout.strip()
if not (REPO / ".git").exists():
    git("init", "-q", "-b", "main")
    git("config", "user.email", "[EMAIL-REDACTED]"); git("config", "user.name", "Brio Latihan")
    (REPO / "kalkulator.py").write_text(
        "def bagi(a, b):\n    return a / b\n")  # bug: ZeroDivisionError tak tertangani
    (REPO / "README.md").write_text("# Kalkulator latihan\n")
    git("add", "."); git("commit", "-qm", "awal")
# (1) Reproduksi: test yang gagal membuktikan issue sebelum diperbaiki
(REPO / "test_kalkulator.py").write_text(
    "from kalkulator import bagi\n"
    "def test_bagi_nol():\n"
    "    try:\n        bagi(1, 0)\n    except ValueError:\n        return\n"
    "    raise AssertionError('harusnya ValueError yang jelas')\n"
    "if __name__ == '__main__':\n    test_bagi_nol(); print('test lulus')\n")
sebelum = subprocess.run([sys.executable, "test_kalkulator.py"], cwd=REPO,
                         capture_output=True, text=True)
assert sebelum.returncode != 0 and "ZeroDivisionError" in sebelum.stderr
print("sebelum perbaikan: test GAGAL (ZeroDivisionError) - issue terreproduksi")
# (2) Branch khusus + perbaikan terkecil, tanpa refactor tak terkait
cabang = git("branch", "--list", "perbaiki-bagi-nol")
git("checkout", "-q", "perbaiki-bagi-nol" if cabang else "-b", *( [] if cabang else ["perbaiki-bagi-nol"]))
(REPO / "kalkulator.py").write_text(
    "def bagi(a, b):\n"
    "    if b == 0:\n"
    "        raise ValueError('pembagi tidak boleh nol')\n"
    "    return a / b\n")
# (3) Jalankan ulang reproduksi + test
sesudah = subprocess.run([sys.executable, "test_kalkulator.py"], cwd=REPO,
                         capture_output=True, text=True)
assert sesudah.returncode == 0 and "test lulus" in sesudah.stdout
print("sesudah perbaikan: test lulus")
# (4) Self-review diff: buang artefak pycache, maksimal 3 file tersentuh
import shutil; shutil.rmtree(REPO / "__pycache__", ignore_errors=True)
(REPO / ".gitignore").write_text("__pycache__/\n")
git("add", ".")
berkas = git("diff", "--cached", "--name-only").splitlines()
assert 1 <= len(berkas) <= 3, berkas
print("diff menyentuh:", berkas)
git("commit", "-qm", "Bagi nol melempar ValueError yang jelas")
pr = """# PR: Bagi nol melempar ValueError yang jelas

Issue: bagi(1, 0) melempar ZeroDivisionError mentah; pemanggil tidak tahu
apakah ini bug internal atau input tidak valid.
Perubahan: cek pembagi nol di kalkulator.py + test reproduksi + .gitignore (3 file).
Bukti pengujian: sebelum perbaikan test gagal ZeroDivisionError;
sesudah perbaikan test lulus.
Risiko/batasan: pemanggil lama yang menangkap ZeroDivisionError perlu
menyesuaikan ke ValueError.
"""
(HERE / "draf-pr.md").write_text(pr)
print("479 r2 OK")
