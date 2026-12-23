"""Audit README portofolio terhadap checklist bukti kemampuan."""
from pathlib import Path
readme = (Path(__file__).parent / "README-contoh.md").read_text().lower()
CHECKLIST = {
    "masalah": "masalah", "demo/tangkapan layar": "demo",
    "cara menjalankan": "cara menjalankan", "keputusan teknis": "keputusan teknis",
    "bukti pengujian": "pengujian",
}
skor = 0
for label, kata in CHECKLIST.items():
    ada = kata in readme
    skor += ada
    print(f"{'OK ' if ada else 'MISS'} {label}")
print(f"skor README {skor}/{len(CHECKLIST)}")
assert skor == len(CHECKLIST)
print("448 OK README memuat masalah, demo, cara jalan, keputusan teknis, bukti uji")
