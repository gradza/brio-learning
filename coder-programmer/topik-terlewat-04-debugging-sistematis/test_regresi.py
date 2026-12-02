#!/usr/bin/env python3
"""Tes regresi untuk program_fixed.py.
Setiap tes memverifikasi satu bug yang dulu ada di program_buggy.py:
- Tes 1 (IndexError): ambil_terakhir([70,80,90]) harus 90, bukan crash.
- Tes 2 (logika):    rata_rata([70,80,90]) harus 80.0, bukan 120.0.
- Tes 3 (KeyError):  ambil_nilai({"nama":"Brio","skor":85}) harus 85.
Ditambah kasus tepi: list kosong untuk ambil_terakhir & rata_rata.
Jalankan: python3 test_regresi.py  (exit 0 = semua lulus)
"""

from program_fixed import ambil_terakhir, rata_rata, ambil_nilai


def test_bug1_index_error():
    assert ambil_terakhir([70, 80, 90]) == 90
    assert ambil_terakhir([5]) == 5
    try:
        ambil_terakhir([])
    except ValueError:
        pass
    else:
        raise AssertionError("list kosong seharusnya ValueError, bukan IndexError")
    print("Tes 1 LULUS: Bug 1 (IndexError) beres — elemen terakhir benar, list kosong ditangani.")


def test_bug2_logika_rata_rata():
    assert rata_rata([70, 80, 90]) == 80.0, "240/3 = 80.0, bukan 240/2 = 120.0"
    assert rata_rata([10, 20]) == 15.0
    assert rata_rata([]) == 0.0, "list kosong tidak boleh ZeroDivisionError"
    print("Tes 2 LULUS: Bug 2 (logika rata-rata) beres — pembagi len(data), kosong -> 0.0.")


def test_bug3_key_error():
    assert ambil_nilai({"nama": "Brio", "skor": 85}) == 85
    print("Tes 3 LULUS: Bug 3 (KeyError) beres — kunci 'skor' dipakai, bukan 'nilai'.")


if __name__ == "__main__":
    test_bug1_index_error()
    test_bug2_logika_rata_rata()
    test_bug3_key_error()
    print("\nSEMUA TES REGRESI LULUS (3/3).")
