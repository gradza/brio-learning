# 496 Portofolio GitHub — README proyek contoh + validator kelengkapan.
# PENGGANTI JUJUR: repo lokal saja, TANPA push ke GitHub.
import re
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
README = FOLDER / "contoh-proyek" / "README.md"

# Bagian wajib README portofolio + kata kunci isi minimumnya.
BAGIAN_WAJIB = {
    "Masalah": ["masalah"],
    "Demo": ["```"],
    "Cara Menjalankan": ["python3", "```"],
    "Keputusan Teknis": ["karena", "bukan"],
    "Pengujian": ["tes", "pytest"],
    "Batasan": ["belum", "tidak"],
}


def validasi_readme(teks):
    masalah = []
    if not teks.startswith("# "):
        masalah.append("tidak ada judul H1")
    bagian = re.split(r"^## ", teks, flags=re.M)[1:]
    peta = {}
    for b in bagian:
        judul, _, isi = b.partition("\n")
        peta[judul.strip()] = isi.strip()
    for nama, kata_kunci in BAGIAN_WAJIB.items():
        if nama not in peta:
            masalah.append(f"bagian '{nama}' hilang")
            continue
        if len(peta[nama]) < 80:
            masalah.append(f"bagian '{nama}' terlalu pendek ({len(peta[nama])} char)")
        for kata in kata_kunci:
            if kata.lower() not in peta[nama].lower():
                masalah.append(f"bagian '{nama}' tidak memuat '{kata}'")
    if "TODO" in teks or "lorem" in teks.lower():
        masalah.append("masih ada placeholder TODO/lorem")
    return masalah, peta


def main():
    teks = README.read_text(encoding="utf-8")
    masalah, peta = validasi_readme(teks)
    assert masalah == [], masalah
    assert set(BAGIAN_WAJIB) <= set(peta)

    # Validator menangkap README tidak lengkap (uji negatif).
    masalah_rusak, _ = validasi_readme("# Judul\n\n## Masalah\nSingkat.\n")
    assert len(masalah_rusak) >= 5, masalah_rusak

    # Proyek contohnya nyata dan bisa diimpor/dijalankan lokal.
    assert (FOLDER / "contoh-proyek" / "pengingat.py").exists()

    print("496 Portofolio GitHub (repo lokal saja, TANPA push)")
    print(f"  README contoh: {len(teks)} char, bagian: {', '.join(peta)}")
    for nama in BAGIAN_WAJIB:
        print(f"    {nama}: {len(peta[nama])} char OK")
    print(f"  validator: README contoh 0 masalah; README rusak terdeteksi "
          f"{len(masalah_rusak)} masalah")
    print("OK 496 README lengkap (masalah/demo/cara jalan/keputusan/pengujian/batasan jujur)")


if __name__ == '__main__':
    main()
