"""L18 Putaran 3 — Laporan Nilai Kelas (reviewId 49).

Program dipecah menjadi fungsi-fungsi kecil, masing-masing satu tugas
dan sekitar 10-15 baris:
  - hitung_rata_rata(daftar_nilai): murni menghitung, dipakai ulang untuk
    rata-rata tiap siswa DAN rata-rata kelas.
  - tentukan_grade(rata_rata): rata-rata -> A/B/C/D.
  - tentukan_status_lulus(rata_rata): rata-rata -> Lulus/Remedial.
  - tampilkan_laporan_siswa(nama, rata_rata, grade, status): hanya mencetak.
  - main(): hanya mengatur alur, tanpa menghitung atau mencetak sendiri.

Daftar kosong ditangani tanpa error: hitung_rata_rata([]) -> None,
tentukan_grade(None) -> "-", tentukan_status_lulus(None) -> "Belum ada nilai".

Uji program: python3 review3_laporan_nilai.py
Uji mandiri fungsi (tanpa menjalankan seluruh program):
  python3 -c "import review3_laporan_nilai as m; ..."
"""


def hitung_rata_rata(daftar_nilai):
    """Satu tugas: rata-rata sebuah daftar nilai.

    Mengembalikan None jika daftar kosong (bukan error, bukan 0.0 yang
    menyesatkan seolah-olah siswanya mendapat nilai nol).
    """
    if not daftar_nilai:
        return None
    return sum(daftar_nilai) / len(daftar_nilai)


def tentukan_grade(rata_rata):
    """Satu tugas: rata-rata -> grade A/B/C/D ('-' jika belum ada nilai)."""
    if rata_rata is None:
        return "-"
    if rata_rata >= 90:
        return "A"
    if rata_rata >= 75:
        return "B"
    if rata_rata >= 60:
        return "C"
    return "D"


def tentukan_status_lulus(rata_rata):
    """Satu tugas: rata-rata -> Lulus (>=60) / Remedial / Belum ada nilai."""
    if rata_rata is None:
        return "Belum ada nilai"
    if rata_rata >= 60:
        return "Lulus"
    return "Remedial"


def tampilkan_laporan_siswa(nama, rata_rata, grade, status):
    """Satu tugas: hanya mencetak laporan satu siswa, tanpa menghitung."""
    print(f"--- Laporan {nama} ---")
    if rata_rata is None:
        print("Rata-rata : - (belum ada nilai)")
    else:
        print(f"Rata-rata : {rata_rata:.2f}")
    print(f"Grade     : {grade}")
    print(f"Status    : {status}")
    print()


def main():
    """Hanya mengatur alur: panggil fungsi kecil untuk tiap siswa,
    lalu hitung rata-rata kelas dengan memakai ulang hitung_rata_rata."""
    siswa = [
        ("Budi", [85, 90, 88]),
        ("Citra", [60, 60, 60]),   # tepat di batas lulus
        ("Dewi", []),              # tanpa nilai sama sekali
    ]

    rata_rata_siswa = []
    for nama, daftar_nilai in siswa:
        rata_rata = hitung_rata_rata(daftar_nilai)
        grade = tentukan_grade(rata_rata)
        status = tentukan_status_lulus(rata_rata)
        tampilkan_laporan_siswa(nama, rata_rata, grade, status)
        if rata_rata is not None:
            rata_rata_siswa.append(rata_rata)

    rata_rata_kelas = hitung_rata_rata(rata_rata_siswa)
    print(f"Rata-rata kelas: {rata_rata_kelas:.2f}")


if __name__ == "__main__":
    main()
