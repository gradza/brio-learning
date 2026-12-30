"""Validator kelengkapan checklist rilis (lesson 601).

Membaca checklist.md di folder yang sama dan memastikan semua seksi wajib
ada serta ambang halt metrik terdefinisi dengan angka.
"""
import re
from pathlib import Path

CHECKLIST = Path(__file__).with_name("checklist.md")

SEKSI_WAJIB = [
    "Identitas aplikasi",
    "Versi",
    "Cadangan kunci signing",
    "Materi toko",
    "Deklarasi data",
    "Rilis bertahap",
]

# Ambang halt yang harus terdefinisi sebagai angka dalam checklist.
AMBANG_WAJIB = {
    "crash-free": r"crash-free < (\d+\.\d+)%",
    "ANR": r"ANR > (\d+\.\d+)%",
    "rating": r"rating turun > (\d+\.\d+) bintang",
}


def main() -> None:
    teks = CHECKLIST.read_text(encoding="utf-8")

    for seksi in SEKSI_WAJIB:
        assert seksi in teks, f"seksi wajib hilang: {seksi}"

    # Rilis bertahap harus menyebut tahapan persentase yang naik.
    persen = [int(p) for p in re.findall(r"(?<![\d.])(\d+)%",
                                         teks.split("Rilis bertahap")[1])]
    tahapan = [p for p in persen if p in (5, 20, 50, 100)]
    assert tahapan == [5, 20, 50, 100], f"tahapan rollout tidak urut: {tahapan}"

    ambang = {}
    for nama, pola in AMBANG_WAJIB.items():
        cocok = re.search(pola, teks)
        assert cocok, f"ambang halt {nama} tidak terdefinisi"
        ambang[nama] = float(cocok.group(1))
    assert ambang["crash-free"] >= 99.0, "ambang crash-free terlalu longgar"
    assert ambang["ANR"] <= 0.5, "ambang ANR terlalu longgar"

    # Item checklist nyata: harus ada kotak centang yang cukup.
    jumlah_item = teks.count("- [ ]")
    assert jumlah_item >= 20, f"item checklist terlalu sedikit: {jumlah_item}"

    print(f"PASS lesson-601: {len(SEKSI_WAJIB)} seksi lengkap, {jumlah_item} item, "
          f"tahapan {tahapan}, ambang halt {ambang}")


if __name__ == "__main__":
    main()
