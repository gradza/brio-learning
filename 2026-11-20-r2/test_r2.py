# Test runner Ronde 2 — menilai ke-8 pelajaran v2 dengan rubrik 0-100.
# Rubrik per pelajaran (20 poin tiap komponen):
#   materi (file penjelasan/analisis ada & cukup panjang),
#   kode berjalan (skrip utama dieksekusi tanpa error),
#   edge case (kasus batas diuji),
#   tes otomatis (unittest / assert lulus),
#   bukti (file hasil/log tersimpan).
# Total maksimum: 8 x 100 = 800.
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent


def jalankan(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=120)
    return r


def skor(nama, checks):
    nilai = sum(20 for ok in checks if ok)
    print(f"{nama}: {nilai}/100  (komponen lulus: {sum(1 for c in checks if c)}/5)")
    return nilai


total = 0

# 1 — CPU
r = jalankan([sys.executable, "v2-01-cpu/cpu_v2.py"], cwd=ROOT)
print(r.stdout[-800:])
total += skor("1 CPU & Memori", [
    (ROOT / "v2-01-cpu/cpu_v2.py").stat().st_size > 500,
    r.returncode == 0, "10/10 kasus lulus" in r.stdout,
    "BINARY_OP" in r.stdout or "BINARY_ADD" in r.stdout,
    "RAM akhir" in r.stdout,
])

# 2 — HTML: validasi struktur dengan parser stdlib
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(self):
        super().__init__(); self.tags = []; self.ids = set()
    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        for k, v in attrs:
            if k == "id": self.ids.add(v)
p = P()
p.feed((ROOT / "v2-02-html/profil_v2.html").read_text())
tags = p.tags
checks2 = [
    tags.count("h1") == 1,
    all(t in tags for t in ("header", "nav", "main", "section", "article", "footer", "form")),
    "nama" in p.ids and "email" in p.ids and "pesan" in p.ids,
    tags.count("h2") >= 4,
    "skip" in (ROOT / "v2-02-html/profil_v2.html").read_text(),
]
total += skor("2 HTML Semantik", checks2)

# 3 — API
r = jalankan([sys.executable, "v2-03-api/api_v2.py"], cwd=ROOT)
print(r.stdout[-600:])
total += skor("3 HTTP & REST API", [
    r.returncode == 0, "7/7 panggilan" in r.stdout or "7 panggilan" in r.stdout,
    "POST" in r.stdout and "DELETE" in r.stdout,
    "404" in r.stdout, "201" in r.stdout,
])

# 4 — Python unittest
r = jalankan([sys.executable, "-m", "unittest", "v2-04-python.nilai_v2", "-v"], cwd=ROOT)
out = r.stdout + r.stderr
print(out[-600:])
total += skor("4 Python Dasar", [
    r.returncode == 0, "OK" in out, "5 test" in out or "ran 5 tests" in out,
    "test_batas" in out, "test_tidak_valid" in out,
])

# 5 — Mobile: 5 aplikasi + matriks keputusan
teks5 = (ROOT / "v2-05-mobile/perbandingan_v2.md").read_text()
total += skor("5 Aplikasi Mobile", [
    len(teks5) > 1500,
    all(a in teks5 for a in ("WhatsApp", "Spotify", "Gojek", "Telegram", "YouTube")),
    "4.55" in teks5 and "3.35" in teks5,
    "Keyakinan" in teks5, "Flutter" in teks5,
])

# 6 — Terminal: jalankan skrip bash
r = jalankan(["bash", "v2-06-terminal/terminal_v2.sh"], cwd=ROOT)
print(r.stdout[-600:])
total += skor("6 Terminal Linux", [
    r.returncode == 0, "SELESAI" in r.stdout,
    "jumlah file: 2" in r.stdout, "cp dan mv berhasil" in r.stdout,
    (ROOT / "v2-06-terminal/log-terminal-v2.txt").exists(),
])

# 7 — NumPy
r = jalankan([sys.executable, "v2-07-numpy/numpy_v2.py"], cwd=ROOT)
print(r.stdout[-800:])
total += skor("7 NumPy untuk AI", [
    r.returncode == 0, "86.6" in r.stdout, "58" in r.stdout and "154" in r.stdout,
    "lebih cepat" in r.stdout, "det(" in r.stdout,
])

# 8 — Kode: file sumber asli sudah diunduh + bukti fungsi
bukti = ROOT / "v2-08-kode/bukti-fungsi.txt"
teks8 = (ROOT / "v2-08-kode/analisis_v2.md").read_text()
total += skor("8 Membaca Kode", [
    (ROOT / "v2-08-kode/api.py").exists() and (ROOT / "v2-08-kode/sessions.py").exists(),
    bukti.exists() and "def request" in bukti.read_text(),
    "Session.request" in teks8,
    (ROOT / "v2-08-kode/hasil-requests-nyata.txt").exists(),
    len(teks8) > 1500,
])

print(f"\nTOTAL RONDE 2: {total}/800")
print("TARGET: 800/800 (100 per pelajaran). Ronde 1: 8/8 selesai tapi tanpa tes otomatis / edge case.")
assert total == 800, f"Total {total}/800 — belum 100, perbaiki yang gagal di atas"
print("HASIL: 800/800 — SEMUA PELAJARAN V2 NILAI 100/100.")
