"""479 r3: tinjauan maintainer atas PR sendiri - issue paginasi off-by-one,
reproduksi gagal->lolos, diff minimal, 3 pertanyaan kritis + jawaban, draf PR.
Repo git lokal latihan, bukan PR GitHub sungguhan."""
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
    (REPO / "paginasi.py").write_text(
        "def halaman(items, nomor, ukuran):\n"
        "    mulai = nomor * ukuran  # bug: halaman 1 seharusnya mulai 0\n"
        "    return items[mulai:mulai + ukuran]\n")
    (REPO / "README.md").write_text("# Paginasi latihan\n")
    git("add", "."); git("commit", "-qm", "awal")
(REPO / "test_paginasi.py").write_text(
    "from paginasi import halaman\n"
    "data = list(range(1, 26))\n"
    "assert halaman(data, 1, 10) == list(range(1, 11)), halaman(data, 1, 10)\n"
    "assert halaman(data, 3, 10) == [21, 22, 23, 24, 25]\n"
    "print('test lulus')\n")
sebelum = subprocess.run([sys.executable, "test_paginasi.py"], cwd=REPO,
                         capture_output=True, text=True)
assert sebelum.returncode != 0
print("sebelum perbaikan: test GAGAL (halaman 1 melewatkan 10 item pertama)")
cabang = git("branch", "--list", "perbaiki-paginasi")
git("checkout", "-q", *(["perbaiki-paginasi"] if cabang else ["-b", "perbaiki-paginasi"]))
(REPO / "paginasi.py").write_text(
    "def halaman(items, nomor, ukuran):\n"
    "    mulai = (nomor - 1) * ukuran\n"
    "    return items[mulai:mulai + ukuran]\n")
sesudah = subprocess.run([sys.executable, "test_paginasi.py"], cwd=REPO,
                         capture_output=True, text=True)
assert sesudah.returncode == 0 and "test lulus" in sesudah.stdout
print("sesudah perbaikan: test lulus")
import shutil; shutil.rmtree(REPO / "__pycache__", ignore_errors=True)
(REPO / ".gitignore").write_text("__pycache__/\n")
git("add", ".")
berkas = git("diff", "--cached", "--name-only").splitlines()
assert set(berkas) <= {"paginasi.py", "test_paginasi.py", ".gitignore"}, berkas
diff = git("diff", "--cached")
git("commit", "-qm", "Paginasi halaman 1 mulai dari item pertama")
tanya = [
    ("Mengapa nomor halaman berbasis 1, bukan 0?",
     "API publik yang ada memakai 1 (README/issue); mengubahnya mematahkan pemanggil."),
    ("Apa yang terjadi untuk nomor halaman 0 atau negatif?",
     "Di luar scope issue; mulai negatif memberi irisan kosong/aneh - dicatat sebagai risiko, usul issue terpisah untuk validasi."),
    ("Mengapa tidak sekalian refactor modul paginasi?",
     "Diff kecil mudah ditinjau; refactor terpisah agar revert aman."),
]
pr = """# PR: Paginasi halaman 1 mulai dari item pertama

Masalah: halaman(data, 1, 10) melewatkan 10 item pertama.
Akar penyebab: offset dihitung nomor*ukuran, seharusnya (nomor-1)*ukuran.
Perubahan: satu baris di paginasi.py + test reproduksi + .gitignore.
Bukti: sebelum perbaikan test gagal; sesudah perbaikan test lulus.
Risiko/batasan: nomor halaman <=0 belum divalidasi (issue terpisah).
"""
(HERE / "draf-pr.md").write_text(pr)
print("diff:", berkas, "| 3 pertanyaan maintainer terjawab")
for q, a in tanya:
    print("Q:", q, "A:", a)
print("479 r3 OK")
