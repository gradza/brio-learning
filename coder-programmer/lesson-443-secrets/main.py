"""Audit secret contoh di repo latihan, pindah ke env, .env.example, rotasi."""
import os, re
from pathlib import Path

D = Path(__file__).parent
# Berkas "repo" contoh yang sengaja mengandung token PALSU untuk diaudit:
(D / "config_contoh.py").write_text('API_KEY = "contoh-token-palsu-1234567890"\nDEBUG = True\n')
pola = re.compile(r'(?i)(api_key|token|password|secret)\s*=\s*["\'][^"\']+["\']')
temuan = []
for berkas in D.glob("*.py"):
    if berkas.name == "main.py":
        continue
    for i, baris in enumerate(berkas.read_text().splitlines(), 1):
        if pola.search(baris):
            temuan.append(f"{berkas.name}:{i}")
print("temuan secret ter-hardcode:", temuan)
assert temuan == ["config_contoh.py:1"]

# Perbaikan: baca dari lingkungan, contoh tanpa nilai, .gitignore menutup .env
(D / "config_aman.py").write_text(
    'import os\nAPI_KEY = os.environ["API_KEY"]  # gagal keras bila belum diset\n')
(D / ".env.example").write_text("API_KEY=\n")  # nama saja, TANPA nilai rahasia
(D / ".gitignore").write_text(".env\n")
os.environ["API_KEY"] = "nilai-dari-lingkungan"
ns = {}
exec((D / "config_aman.py").read_text(), ns)
assert ns["API_KEY"] == "nilai-dari-lingkungan"
assert "contoh-token" not in (D / ".env.example").read_text()
print("langkah bila secret ASLI bocor: 1) cabut/rotasi SEGERA 2) audit pemakaian")
print("3) bersihkan histori git 4) baru .gitignore + env (menghapus dari HEAD saja tidak cukup)")
print("443 OK secret contoh ditemukan, dipindah ke env, .env.example bersih")
