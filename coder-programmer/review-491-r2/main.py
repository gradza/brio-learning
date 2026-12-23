"""491 r2: audit + rotasi secret, repo git dummy NYATA, token palsu saja."""
import os, pathlib, subprocess, tempfile

TOKEN_LAMA = "TOKEN_PALSU_LAMA_1234567890"
TOKEN_BARU = "TOKEN_PALSU_BARU_0987654321"

def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args],
                          capture_output=True, text=True, check=True).stdout

with tempfile.TemporaryDirectory() as td:
    repo = pathlib.Path(td)
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "[EMAIL-REDACTED]")
    git(repo, "config", "user.name", "Latihan")
    (repo / "config.txt").write_text(f"API_KEY={TOKEN_LAMA}\n")
    git(repo, "add", "."); git(repo, "commit", "-qm", "config awal")
    (repo / "config.txt").write_text("API_KEY=dari-environment\n")
    git(repo, "add", "."); git(repo, "commit", "-qm", "hapus token")
    riwayat = git(repo, "log", "-p", "-S", TOKEN_LAMA)
    assert TOKEN_LAMA in riwayat
    print("token palsu MASIH ada di riwayat git log -p -S, walau commit "
          "terbaru bersih: menghapus != mencabut; salinan/bot bisa sudah "
          "mengambilnya, jadi wajib rotasi.")

# Skrip pemeriksa: pola secret -> exit non-nol.
import re, sys
POLA = re.compile(r"(API_KEY|password|secret)\s*=\s*\S{8,}", re.I)
def cek(teks):
    return 1 if POLA.search(teks) else 0
assert cek("halo dunia\n") == 0
assert cek(f"API_KEY={TOKEN_LAMA}\n") == 1
print("cek-secret: file bersih exit 0, file bertoken exit 1")

# Aplikasi membaca env, gagal jelas bila kosong, log tersamar, rotasi.
def jalankan_app(env, token_sah):
    secret = env.get("API_KEY", "")
    if not secret:
        raise SystemExit("ERROR: API_KEY kosong, berhenti")
    tersamar = secret[:3] + "-****" + secret[-4:]
    sah = secret == token_sah
    print(f"log: secret={tersamar} diterima={sah}")
    assert TOKEN_LAMA not in tersamar and TOKEN_BARU not in tersamar
    return sah

try:
    jalankan_app({}, TOKEN_LAMA); raise AssertionError("harusnya gagal")
except SystemExit as e:
    print("env kosong ->", e)
assert jalankan_app({"API_KEY": TOKEN_LAMA}, TOKEN_LAMA) is True
# Rotasi: ganti env saja, kode sama, token lama tidak diterima lagi.
assert jalankan_app({"API_KEY": TOKEN_BARU}, TOKEN_BARU) is True
assert jalankan_app({"API_KEY": TOKEN_LAMA}, TOKEN_BARU) is False
print("rotasi terbukti: token baru diterima, token lama ditolak, "
      "tanpa ubah kode")
print("491 r2 OK")
