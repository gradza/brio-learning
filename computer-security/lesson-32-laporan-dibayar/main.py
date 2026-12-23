"""Linter laporan bounty: judul fungsi+akar+dampak terukur, struktur, anti-overclaim."""
import re
SECTIONS = ["## Ringkasan", "## Langkah reproduksi", "## Dampak", "## Perbaikan"]
OVERCLAIM = ["seluruh sistem", "semua pengguna pasti", "pasti bisa mengambil alih",
             "critical!!!", "100% exploitable"]

def lint(title: str, body: str) -> list[str]:
    errs = []
    # Judul: fungsi + akar masalah + dampak; proksi: >=8 kata, ada kata dampak, ada angka/ukuran
    if len(title.split()) < 8: errs.append("judul terlalu pendek (fungsi+akar+dampak)")
    if not re.search(r"\d", title): errs.append("judul tanpa ukuran dampak terukur (angka)")
    if not any(w in title.lower() for w in ("sehingga", "memungkinkan", "mengakibatkan")):
        errs.append("judul tanpa penghubung dampak (sehingga/memungkinkan)")
    for s in SECTIONS:
        if s not in body: errs.append(f"bagian hilang: {s}")
    steps = re.findall(r"^\d+\.", body, re.M)
    if len(steps) < 3: errs.append("langkah reproduksi < 3 langkah bernomor")
    for w in OVERCLAIM:
        if w in body.lower(): errs.append(f"overclaim: '{w}' — pisahkan bukti vs potensi")
    if "in-scope" not in body and "lab" not in body.lower():
        errs.append("tidak menyebut batas pengujian (lab/in-scope)")
    return errs

GOOD_TITLE = ("Endpoint GET /api/users/{id} tanpa otorisasi per-objek sehingga "
              "akun biasa membaca email 1 pengguna lain per permintaan")
GOOD_BODY = """## Ringkasan
IDOR di lab: akun biasa membaca data pengguna lain.
## Langkah reproduksi
1. Login akun lab A.
2. GET /api/users/2 dengan token A.
3. Respons 200 berisi email B.
## Dampak
1 record pengguna lain terbaca per permintaan di lab; belum diuji di produksi.
## Perbaikan
Cek kepemilikan objek di server pada setiap permintaan (in-scope lab saja).
"""
# Ronde 1: laporan baik lolos; judul generik "IDOR" ditolak
assert lint(GOOD_TITLE, GOOD_BODY) == [], lint(GOOD_TITLE, GOOD_BODY)
assert lint("IDOR", GOOD_BODY)

# Ronde 2: overclaim & tanpa langkah ditolak
bad = GOOD_BODY.replace("1 record", "seluruh sistem") 
assert any("overclaim" in e for e in lint(GOOD_TITLE, bad))
assert lint(GOOD_TITLE, "## Ringkasan\nsaja")

# Ronde 3: judul tanpa angka/penghubung dampak ditolak walau panjang
assert lint("Fungsi reset password memiliki token yang lemah dan berbahaya sekali", GOOD_BODY)
print("32 laporan-dibayar: PASS (judul terukur, 4 bagian, anti-overclaim)")
