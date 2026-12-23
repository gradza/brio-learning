"""Validator panduan technical writing (stdlib-only).

Memeriksa panduan.md: ada prasyarat, langkah bernomor, verifikasi, dan
bagian jika-gagal; langkah yang membingungkan hasil baca ulang kritis
sudah ditandai dan diperbaiki (menyebut baris PASS persis, bukan
"periksa hasilnya" yang kabur).
"""
import re
import sys
from pathlib import Path

GUIDE = Path(__file__).with_name("panduan.md")


def main() -> int:
    text = GUIDE.read_text(encoding="utf-8")

    for section in ("## Prasyarat", "## Langkah", "## Verifikasi", "## Jika gagal"):
        assert section in text, f"bagian hilang: {section}"
        print(f"bagian ada: {section}")

    steps = re.findall(r"^\d+\.\s", text, re.M)
    assert len(steps) >= 3, steps
    print(f"langkah bernomor: {len(steps)}")

    # Setengah halaman: ringkas, bukan esai.
    words = len(text.split())
    assert 150 <= words <= 450, words
    print(f"panjang panduan: {words} kata (setengah halaman)")

    # Langkah membingungkan ditandai jujur dan perbaikannya hadir.
    assert "hasil baca ulang kritis" in text
    assert "periksa hasilnya" in text  # bunyi lama yang kabur, dikutip
    assert "PASS lesson-523-sre" in text  # perbaikan: hasil persis disebut
    assert "echo $?" in text              # verifikasi kode keluar konkret
    print("langkah membingungkan ditandai + diperbaiki (PASS persis, echo $?)")

    # Kejujuran pengganti: baca ulang kritis oleh penulis sendiri,
    # BUKAN uji teman manusia (tidak ada teman manusia yang menguji).
    note = ("catatan jujur: panduan diuji lewat baca ulang kritis oleh "
            "penulis sendiri, bukan oleh teman manusia")
    print(note)
    print("PASS lesson-528-technical-writing")
    return 0


if __name__ == "__main__":
    sys.exit(main())
