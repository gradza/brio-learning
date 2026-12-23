"""Periksa struktur panduan diagnosis (gejala, tabel, verifikasi, revisi)."""
from pathlib import Path
t = Path(__file__).with_name("panduan.md").read_text()
for wajib in ["Gejala persis", "Pertanyaan pemandu", "Cara memeriksa", "Berhasil jika",
              "Jika masih gagal", "Catatan revisi", "ModuleNotFoundError"]:
    assert wajib in t, wajib
baris_tabel = [b for b in t.splitlines() if b.startswith("|") and "---" not in b]
assert len(baris_tabel) >= 4  # header + minimal 3 baris diagnosis
# Solusi final tidak muncul di baris diagnosis pertama:
assert "pip install" not in baris_tabel[1]
print(f"144-r2 OK: panduan {len(baris_tabel)-1} baris diagnosis, ada verifikasi+revisi")
