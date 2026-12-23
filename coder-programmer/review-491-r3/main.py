"""491 r3: tanam 3 secret PALSU, pindai, bersihkan, hook, masking.
Nilai secret tidak pernah dicetak ke laporan (hanya lokasi+jenis).
"""
import pathlib, re, subprocess, sys, tempfile

PALSU = {
    "kode.py": 'API_KEY = "palsu-token-1234567890"\n',
    "ci.yml": "DB_PASSWORD: palsu-sandi-0987654321\n",
    "app.log": "mulai private_key=palsu-kunci-abcdef123456\n",
}
POLA = [
    ("token API", re.compile(r"API_KEY\s*=\s*\S+")),
    ("kata sandi DB", re.compile(r"DB_PASSWORD\s*:\s*\S+")),
    ("private key", re.compile(r"private_key=\S+")),
]

def pindai(folder):
    temuan = []
    for berkas in sorted(pathlib.Path(folder).glob("*")):
        if berkas.is_file():
            teks = berkas.read_text(errors="ignore")
            # Referensi secret manager / masking bukan secret tertanam.
            teks = chr(10).join(b for b in teks.splitlines()
                             if "environ" not in b and "secrets." not in b
                             and "REDACTED" not in b)
            for jenis, pola in POLA:
                if pola.search(teks):
                    temuan.append((berkas.name, jenis))
    return temuan

with tempfile.TemporaryDirectory() as td:
    repo = pathlib.Path(td)
    for nama, isi in PALSU.items():
        (repo / nama).write_text(isi)
    temuan = pindai(repo)
    print("temuan pindai (lokasi+jenis, tanpa nilai):", temuan)
    assert len(temuan) == 3
    # Bersihkan: referensi secret manager, bukan nilai.
    (repo / "kode.py").write_text(
        "import os\nAPI_KEY = os.environ['API_KEY']  # dari secret manager\n")
    (repo / "ci.yml").write_text("DB_PASSWORD: ${{ secrets.DB_PASSWORD }}\n")
    (repo / "app.log").write_text("mulai private_key=***REDACTED***\n")
    assert pindai(repo) == []
    print("pindai akhir: bersih")

    # Hook pre-commit sederhana: tolak bila pola secret di staged diff.
    hook = repo / "cek_secret.py"
    hook.write_text(
        "import re,sys\n"
        "pola=re.compile(r'(API_KEY|DB_PASSWORD|private_key)\\s*[:=]\\s*\\S{8,}')\n"
        "teks=open(sys.argv[1]).read()\n"
        "sys.exit(1 if pola.search(teks) and 'REDACTED' not in teks "
        "and 'secrets.' not in teks and 'environ' not in teks else 0)\n")
    kotor = repo / "kotor.txt"; kotor.write_text('API_KEY = "palsu-lagi-123456"\n')
    bersih = repo / "bersih.txt"; bersih.write_text("halo\n")
    r1 = subprocess.run([sys.executable, str(hook), str(kotor)])
    r2 = subprocess.run([sys.executable, str(hook), str(bersih)])
    print(f"hook: perubahan kotor exit={r1.returncode} (ditolak), "
          f"bersih exit={r2.returncode} (lolos)")
    assert r1.returncode == 1 and r2.returncode == 0

def mask(teks):
    return re.sub(r"((?:API_KEY|password|private_key)\s*[:=]\s*)\S+",
                  r"\1***REDACTED***", teks, flags=re.I)

log = mask('API_KEY=palsu-token-1234567890 password: palsu-sandi-1')
print("log termasking:", log)
assert "palsu" not in log and "***REDACTED***" in log

def mulai(env):
    if not env.get("API_KEY"):
        raise SystemExit("ERROR: API_KEY wajib dari secret manager, kosong")
    return "siap (nilai tidak dicetak)"

try:
    mulai({}); raise AssertionError
except SystemExit as e:
    print("validasi startup:", e)
print(mulai({"API_KEY": "palsu"}))
print("491 r3 OK")
