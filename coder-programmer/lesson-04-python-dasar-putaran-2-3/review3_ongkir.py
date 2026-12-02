# Review 3 — Pelajaran 4: Python Dasar (variabel, tipe data, kontrol alur)
# Ronde 1: nilai ujian. V2: klasifikasi_nilai + unittest.
# Review 2: tarif parkir (5000/3000, batas 50000).
# Review 3 (BARU): tarif ongkir kirim paket — berat + jarak + express,
# plus for loop memproses daftar paket dan while loop antrean muat.
# Data BARU: tarif 9000/15000/3000 per kg, 2000 per km, express x1.5.
import math
import unittest


def ongkir(berat_kg, jarak_km, express=False):
    """Ongkir: dasar menurut berat, tambah menurut jarak > 5 km, express x1.5."""
    if isinstance(berat_kg, bool) or not isinstance(berat_kg, (int, float)):
        raise ValueError("berat harus berupa angka")
    if isinstance(jarak_km, bool) or not isinstance(jarak_km, (int, float)):
        raise ValueError("jarak harus berupa angka")
    if berat_kg <= 0:
        raise ValueError("berat harus > 0")
    if jarak_km < 0:
        raise ValueError("jarak tidak boleh negatif")
    if berat_kg <= 1:
        dasar = 9000
    elif berat_kg <= 5:
        dasar = 15000
    else:
        dasar = 15000 + math.ceil(berat_kg - 5) * 3000
    tambahan_jarak = 0
    if jarak_km > 5:
        tambahan_jarak = math.ceil(jarak_km - 5) * 2000
    total = dasar + tambahan_jarak
    if express:
        total = int(total * 1.5)
    return total


def proses_paket(daftar):
    """daftar: list (nama, berat, jarak, express). Kembalikan list (nama, ongkir)."""
    hasil = []
    for nama, berat, jarak, express in daftar:
        hasil.append((nama, ongkir(berat, jarak, express)))
    return hasil


def muat_sampai_batas(daftar_berat, batas_kg=10):
    """while: ambil paket dari antrean sampai total berat melebihi batas."""
    dimuat, total = [], 0
    i = 0
    while i < len(daftar_berat) and total + daftar_berat[i] <= batas_kg:
        total += daftar_berat[i]
        dimuat.append(daftar_berat[i])
        i += 1
    return dimuat, total


class TestOngkir(unittest.TestCase):
    def test_ringan_dekat(self):
        self.assertEqual(ongkir(0.5, 3), 9000)
        self.assertEqual(ongkir(1, 5), 9000)

    def test_sedang(self):
        self.assertEqual(ongkir(3, 4), 15000)
        self.assertEqual(ongkir(5, 5), 15000)

    def test_berat(self):
        self.assertEqual(ongkir(7, 3), 21000)
        self.assertEqual(ongkir(5.2, 3), 18000)

    def test_jauh(self):
        self.assertEqual(ongkir(1, 10), 19000)
        self.assertEqual(ongkir(1, 5.5), 11000)

    def test_express(self):
        self.assertEqual(ongkir(2, 8, express=True), 31500)
        self.assertEqual(ongkir(0.5, 3, express=True), 13500)

    def test_proses_dan_muat(self):
        paket = [("Buku", 0.8, 4, False), ("Laptop", 3, 12, True), ("Baju", 6, 2, False)]
        self.assertEqual(
            proses_paket(paket),
            [("Buku", 9000), ("Laptop", 43500), ("Baju", 18000)],
        )
        dimuat, total = muat_sampai_batas([2, 3, 4, 5])
        self.assertEqual((dimuat, total), ([2, 3, 4], 9))

    def test_tidak_valid(self):
        for b, j in ((0, 3), (-1, 3), (2, -1), ("2", 3), (True, 3)):
            with self.assertRaises(ValueError, msg=repr((b, j))):
                ongkir(b, j)


if __name__ == "__main__":
    unittest.main(verbosity=2)
