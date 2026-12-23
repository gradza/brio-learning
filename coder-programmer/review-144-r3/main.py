"""Audit panduan + simulasi mentoring bertanya (tanpa memberi jawaban langsung)."""
from pathlib import Path
t = Path(__file__).with_name("panduan.md").read_text()
for wajib in ["Prasyarat", "Gejala", "Verifikasi", "Berhasil jika", "Jika masih gagal"]:
    assert wajib in t, wajib
pertanyaan = ["Menurutmu kunci apa yang dicari kode, dan apa buktinya dari pesan error?",
              "Kunci apa saja yang sebenarnya ada di data.json?",
              "Percobaan terkecil apa untuk membuktikan dugaanmu?"]
respons = ["'nama', dari KeyError-nya.", "Ternyata kuncinya 'name'.",
           "Cetak keys() dulu, lalu samakan ejaannya."]
assert len(pertanyaan) == len(respons) == 3
# Simulasi masalahnya sendiri:
data = {"name": "Brio"}
try:
    data["nama"]; raise AssertionError("harusnya KeyError")
except KeyError:
    pass
assert data.get("name") == "Brio"
print("144-r3 OK: panduan lengkap, 3 pertanyaan pemandu, KeyError terverifikasi")
