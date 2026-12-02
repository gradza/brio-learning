#!/usr/bin/env python3
"""Versi DIPERBAIKI dari program_buggy.py (lihat debug.md untuk prosesnya).
Perbaikan 1: data[len(data)]      -> data[-1]  (atau data[len(data)-1])
Perbaikan 2: sum / (len-1)        -> sum / len(data); list kosong -> 0.0
Perbaikan 3: siswa["nilai"]       -> siswa["skor"]
"""

DATA_NILAI = [70, 80, 90]
SISWA = {"nama": "Brio", "skor": 85}


def ambil_terakhir(data):
    if not data:
        raise ValueError("data kosong, tidak ada elemen terakhir")
    return data[-1]


def rata_rata(data):
    if not data:
        return 0.0
    return sum(data) / len(data)


def ambil_nilai(siswa):
    return siswa["skor"]


if __name__ == "__main__":
    print("Terakhir:", ambil_terakhir(DATA_NILAI))
    print("Rata-rata:", rata_rata(DATA_NILAI))
    print("Nilai siswa:", ambil_nilai(SISWA))
