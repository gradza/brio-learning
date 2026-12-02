"""Pelajaran 16 — Fungsi, List, dan Dict di Python (Putaran 1).
List berisi 3 dict siswa (nama + list nilai), fungsi rata_rata dan
fungsi nilai_tertinggi; cetak nama tiap siswa beserta rata-rata dan
nilai tertingginya; tambah satu siswa baru lalu cetak ulang.
"""


def rata_rata(nilai: list[int]) -> float:
    return sum(nilai) / len(nilai)


def nilai_tertinggi(nilai: list[int]) -> int:
    return max(nilai)


def cetak_laporan(siswa_list: list[dict]) -> None:
    for siswa in siswa_list:
        print(
            f"{siswa['nama']}: rata-rata {rata_rata(siswa['nilai']):.1f}, "
            f"nilai tertinggi {nilai_tertinggi(siswa['nilai'])}"
        )


def main() -> None:
    siswa_list = [
        {"nama": "Alya", "nilai": [80, 90, 85]},
        {"nama": "Budi", "nilai": [70, 75, 68]},
        {"nama": "Citra", "nilai": [95, 88, 92]},
    ]

    print("=== Laporan awal (3 siswa) ===")
    cetak_laporan(siswa_list)

    siswa_list.append({"nama": "Dedi", "nilai": [82, 79, 90]})
    print("\n=== Setelah menambah siswa baru: Dedi ===")
    cetak_laporan(siswa_list)


if __name__ == "__main__":
    main()
