"""479 Open source: repo latihan LOKAL kecil, issue reproduksi -> fix -> test lulus.
Pengganti jujur: TIDAK ada akses internet dan TIDAK ada PR nyata;
CONTRIBUTING/issue adalah artefak lokal, fix diuji lokal."""
from pathlib import Path
from diskon import persen_diskon
d = Path(__file__).parent
assert "reproduksi" in (d / "CONTRIBUTING.md").read_text()
assert "ZeroDivisionError" in (d / "issue.md").read_text()
# Reproduksi bug lama (logika sebelum fix) memang gagal:
def versi_lama(a, b):
    return (a - b) / a * 100
try:
    versi_lama(0, 0)
    raise AssertionError("versi lama seharusnya ZeroDivisionError")
except ZeroDivisionError:
    pass
# Fix lulus test:
assert persen_diskon(0, 0) == 0.0
assert persen_diskon(100, 80) == 20.0
assert persen_diskon(200, 200) == 0.0
print("OK 479: issue direproduksi, fix lokal lulus test (tanpa internet/PR nyata)")
