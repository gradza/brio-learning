#!/usr/bin/env python3
"""Program SENGAJA mengandung 3 bug (untuk latihan debugging).
JANGAN dipakai sebagai referensi yang benar — lihat program_fixed.py.
Bug 1: IndexError   — akses elemen terakhir dengan indeks len(data).
Bug 2: Logika salah — rata-rata membagi dengan len(data)-1, bukan len(data).
Bug 3: KeyError     — akses kunci 'nilai' pada dict yang kuncinya 'skor'.
Jalankan: python3 program_buggy.py  -> akan crash pada Bug 1.
"""

DATA_NILAI = [70, 80, 90]
SISWA = {"nama": "Brio", "skor": 85}


def ambil_terakhir(data):
    # BUG 1: indeks valid terakhir adalah len(data)-1, bukan len(data).
    return data[len(data)]


def rata_rata(data):
    # BUG 2: pembagi seharusnya len(data), bukan len(data) - 1.
    return sum(data) / (len(data) - 1)


def ambil_nilai(siswa):
    # BUG 3: kunci yang benar adalah 'skor', bukan 'nilai'.
    return siswa["nilai"]


if __name__ == "__main__":
    print("Terakhir:", ambil_terakhir(DATA_NILAI))
    print("Rata-rata:", rata_rata(DATA_NILAI))
    print("Nilai siswa:", ambil_nilai(SISWA))
