# Review 2 — Pelajaran 4: Python Dasar (variabel, tipe data, kontrol alur)
# Ronde 1: klasifikasi nilai ujian (if/elif/else + input).
# V2: klasifikasi_nilai murni + unittest 12 kasus (batas 80/60).
# Review 2 (BARU): tarif parkir — domain & aturan BERBEDA, tetap if/elif/else
# + validasi + pembulatan jam ke atas. Data BARU: tarif 5000/3000, batas 50000.
import math
import unittest

TARIF_JAM_PERTAMA = 5000
TARIF_JAM_BERIKUT = 3000
BATAS_HARIAN = 50000
DISKON_MEMBER = 0.10


def biaya_parkir(jam, member=False):
    """jam boleh desimal (2.5 jam = 3 jam ditagih). Member: diskon 10%."""
    if isinstance(jam, bool) or not isinstance(jam, (int, float)):
        raise ValueError("jam harus berupa angka")
    if jam <= 0:
        raise ValueError("jam harus > 0")
    jam_tagih = math.ceil(jam)
    total = TARIF_JAM_PERTAMA + max(0, jam_tagih - 1) * TARIF_JAM_BERIKUT
    total = min(total, BATAS_HARIAN)
    if member:
        total = int(total * (1 - DISKON_MEMBER))
    return total


class TestParkir(unittest.TestCase):
    def test_jam_pertama(self):
        self.assertEqual(biaya_parkir(1), 5000)
        self.assertEqual(biaya_parkir(0.5), 5000)

    def test_jam_berikut(self):
        self.assertEqual(biaya_parkir(2), 8000)
        self.assertEqual(biaya_parkir(2.5), 11000)  # ceil -> 3 jam
        self.assertEqual(biaya_parkir(5), 17000)

    def test_batas_harian(self):
        self.assertEqual(biaya_parkir(24), 50000)
        self.assertEqual(biaya_parkir(100), 50000)

    def test_member(self):
        self.assertEqual(biaya_parkir(2, member=True), 7200)
        self.assertEqual(biaya_parkir(24, member=True), 45000)

    def test_tidak_valid(self):
        for buruk in (0, -1, -2.5, "3", None, True):
            with self.assertRaises(ValueError, msg=repr(buruk)):
                biaya_parkir(buruk)


if __name__ == "__main__":
    unittest.main(verbosity=2)
