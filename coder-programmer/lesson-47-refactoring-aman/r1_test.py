"""L47 — 2 test perilaku untuk hitung_total_belanja (jaring pengaman refactor).
Test ditulis DULU terhadap fungsi lama, lalu dijalankan lagi setelah refactor
(terhadap fungsi baru) — harus tetap hijau.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r1_refactor import hitung_total_belanja, hitung_total_belanja_baru

def test_member_dekat():
    # 100.000 x 2 = 200.000; member -10% = 180.000; pajak +11% = 199.800;
    # ongkir <=5 km = 10.000 -> 209.800
    assert hitung_total_belanja(100000, 2, True, 3) == 209800
    assert hitung_total_belanja_baru(100000, 2, True, 3) == 209800

def test_bukan_member_jauh():
    # 50.000 x 1 = 50.000; tanpa diskon; pajak = 55.500; ongkir 10 km = 20.000
    assert hitung_total_belanja(50000, 1, False, 10) == 75500
    assert hitung_total_belanja_baru(50000, 1, False, 10) == 75500

if __name__ == "__main__":
    test_member_dekat()
    test_bukan_member_jauh()
    print("L47 test OK: 2 test perilaku hijau sebelum dan sesudah refactor")
