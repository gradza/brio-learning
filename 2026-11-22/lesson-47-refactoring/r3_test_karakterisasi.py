"""L47 Review 3 — Characterization test (4 kasus, ditulis SEBELUM refactoring).
2 jalur normal, 1 edge case (berat/jarak 0 + nilai batas), 1 jalur error.
Dijalankan terhadap r3_sebelum/ dan setiap langkah refactoring — hasilnya harus
IDENTIK di semua langkah.
"""
import importlib.util
import os
import sys


def muat_biaya(path_modul):
    direktori = os.path.dirname(os.path.abspath(path_modul))
    if direktori not in sys.path:
        sys.path.insert(0, direktori)
    spec = importlib.util.spec_from_file_location("biaya", path_modul)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def jalankan_test(path_modul):
    biaya = muat_biaya(path_modul)
    hitung = biaya.hitung_biaya_kirim
    hasil = {}
    # 1) Jalur normal: ringan + dekat, reguler, non-member
    hasil["normal_ringan"] = hitung(3, 10, False, False)
    # 2) Jalur normal: berat sedang + jauh, ekspres, member
    hasil["normal_ekspres_member"] = hitung(8, 30, True, True)
    # 3) Edge: berat 0 + jarak 0; dan nilai batas (berat 5, jarak 20; berat 10, jarak 50)
    hasil["edge_nol"] = hitung(0, 0, False, False)
    hasil["batas_5_20"] = hitung(5, 20, False, False)
    hasil["batas_10_50"] = hitung(10, 50, False, False)
    # 4) Jalur error: negatif, berat berlebih, jarak berlebih
    for label, args in (("negatif", (-1, 10, False, False)),
                        ("berat_lebih", (25, 10, False, False)),
                        ("jarak_lebih", (3, 150, False, False))):
        try:
            hitung(*args)
            hasil[label] = "TIDAK ERROR (SALAH)"
        except ValueError:
            hasil[label] = "ValueError (benar)"

    diharapkan = {
        "normal_ringan": 21000,
        "normal_ekspres_member": 77400,
        "edge_nol": 10000,
        "batas_5_20": 30000,
        "batas_10_50": 57000,
        "negatif": "ValueError (benar)",
        "berat_lebih": "ValueError (benar)",
        "jarak_lebih": "ValueError (benar)",
    }
    for kunci, nilai in diharapkan.items():
        assert hasil[kunci] == nilai, f"{kunci}: {hasil[kunci]} != {nilai}"
    return hasil


if __name__ == "__main__":
    hasil = jalankan_test(sys.argv[1])
    for k, v in hasil.items():
        print(f"  {k}: {v}")
    print(f"Characterization test LOLOS untuk {sys.argv[1]}")
