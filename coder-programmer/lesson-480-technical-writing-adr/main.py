"""480 Technical writing ADR: validasi struktur + revisi kalimat ambigu."""
from pathlib import Path
adr = (Path(__file__).parent / "ADR.md").read_text()
for bagian in ("## Konteks", "## Pilihan", "## Keputusan", "## Konsekuensi"):
    assert bagian in adr, f"ADR harus punya {bagian}"
pilihan = [b for b in adr.splitlines() if b[:2] in ("1.", "2.")]
assert len(pilihan) >= 2, "ADR harus menimbang minimal 2 pilihan"
assert "Positif" in adr and "Negatif" in adr

# Revisi kalimat ambigu -> jelas (siapa, kapan, berapa)
ambigu = "Sistem harus cepat dan data segera diperbarui oleh mereka."
jelas = "API menjawab p95 < 300 ms; worker memperbarui data maks 5 menit setelah event."
def skor_kejelasan(kalimat):
    skor = 0
    if any(c.isdigit() for c in kalimat):
        skor += 1  # ada angka terukur
    if not any(k in kalimat for k in ("cepat", "segera", "mereka", "sesuai kebutuhan")):
        skor += 1  # tanpa kata kabur
    if len(kalimat.split()) <= 20:
        skor += 1  # ringkas
    return skor
assert skor_kejelasan(jelas) == 3 and skor_kejelasan(ambigu) < 3
print("Ambigu :", ambigu)
print("Revisi :", jelas)
print("OK 480: struktur ADR lengkap (konteks/2 pilihan/keputusan/konsekuensi), revisi lebih jelas")
