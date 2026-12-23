# 440 - KeranjangBelanja: padanan unittest/manual dari test_keranjang.py
# KEJUJURAN PENGGANTI: pytest TIDAK terinstal di lingkungan ini sehingga
# test_keranjang.py (artefak gaya pytest: fixture, parametrize, raises match)
# TIDAK dijalankan dengan pytest. Semua kasus yang sama dijalankan di sini
# memakai unittest sampai hijau.
import unittest
from pathlib import Path

from keranjang import KeranjangBelanja


class TestKeranjangBelanja(unittest.TestCase):
    def setUp(self):
        # Padanan fixture pytest: keranjang baru untuk tiap tes (isolasi).
        self.keranjang = KeranjangBelanja()

    def test_keranjang_baru_kosong(self):
        self.assertEqual(self.keranjang.total(), 0)
        self.assertEqual(self.keranjang.total_setelah_diskon(), 0)

    def test_diskon_batas(self):
        # Padanan parametrize batas 99999/100000/499999/500000.
        kasus = [(99_999, 99_999), (100_000, 90_000),
                 (499_999, 449_999.1), (500_000, 400_000)]
        for total_belanja, diharapkan in kasus:
            with self.subTest(total_belanja=total_belanja):
                k = KeranjangBelanja()
                k.tambah("barang", total_belanja, 1)
                self.assertEqual(k.total(), total_belanja)
                self.assertAlmostEqual(k.total_setelah_diskon(), diharapkan)

    def test_harga_tidak_valid(self):
        with self.assertRaisesRegex(ValueError, "harga harus > 0"):
            self.keranjang.tambah("barang", 0, 1)
        with self.assertRaisesRegex(ValueError, "harga harus > 0"):
            self.keranjang.tambah("barang", -5_000, 1)

    def test_jumlah_tidak_valid(self):
        with self.assertRaisesRegex(ValueError, "jumlah harus > 0"):
            self.keranjang.tambah("barang", 10_000, 0)
        with self.assertRaisesRegex(ValueError, "jumlah harus > 0"):
            self.keranjang.tambah("barang", 10_000, -2)

    def test_hapus_tidak_ada(self):
        with self.assertRaises(KeyError):
            self.keranjang.hapus("tidak-ada")

    def test_isolasi_mengisi(self):
        self.keranjang.tambah("beras", 60_000, 2)
        self.assertEqual(self.keranjang.total(), 120_000)

    def test_isolasi_tetap_kosong(self):
        self.assertEqual(self.keranjang.total(), 0)

    def test_urutan_operasi(self):
        k = self.keranjang
        k.tambah("beras", 60_000, 2)
        k.tambah("minyak", 40_000, 1)
        self.assertEqual(k.total(), 160_000)
        self.assertAlmostEqual(k.total_setelah_diskon(), 144_000)
        k.hapus("minyak")
        self.assertEqual(k.total(), 120_000)
        k.tambah("gula", 380_000, 1)
        self.assertEqual(k.total(), 500_000)
        self.assertAlmostEqual(k.total_setelah_diskon(), 400_000)
        k.hapus("beras")
        k.hapus("gula")
        self.assertEqual(k.total(), 0)


if __name__ == "__main__":
    # Artefak pytest harus ada dan memuat fixture/parametrize/raises match.
    artefak = Path(__file__).with_name("test_keranjang.py").read_text(encoding="utf-8")
    for kata in ["@pytest.fixture", "@pytest.mark.parametrize",
                 "pytest.raises", "match=", "99_999", "100_000", "499_999", "500_000"]:
        assert kata in artefak, kata
    print("Catatan jujur: pytest tidak terinstal, test_keranjang.py tidak dijalankan")
    print("dengan pytest; kasus yang sama dijalankan via unittest di bawah ini.")
    unittest.main(verbosity=2)
