# Review 440 r3 - Jalankan padanan unittest dari test_dompet.py.
# KEJUJURAN: pytest tidak terinstal, jadi test_dompet.py (gaya pytest) tidak
# dijalankan dengan pytest; semua kasusnya dijalankan di sini via unittest.
import importlib.util
import unittest

from dompet import DompetDigital

print("pytest terinstal:", importlib.util.find_spec("pytest") is not None,
      "-> memakai padanan unittest (pengganti jujur)")


class TestDompetDigital(unittest.TestCase):
    def setUp(self):
        self.dompet = DompetDigital(100000)  # padanan fixture, isolasi per test

    def test_saldo_awal_terisi_ketika_dibuat_dengan_100000(self):
        self.assertEqual(self.dompet.saldo, 100000)

    def test_saldo_bertambah_ketika_top_up_positif(self):
        self.assertEqual(self.dompet.top_up(50000), 150000)

    def test_isolasi_fixture_ketika_test_lain_mengubah_saldo(self):
        self.dompet.bayar(100000)
        self.assertEqual(self.dompet.saldo, 0)

    def test_top_up_gagal_ketika_nominal_tidak_positif(self):
        for nominal in (0, -1):  # padanan parametrize
            with self.subTest(nominal=nominal):
                with self.assertRaises(ValueError):
                    self.dompet.top_up(nominal)
                self.assertEqual(self.dompet.saldo, 100000)

    def test_bayar_gagal_ketika_nominal_tidak_positif(self):
        for nominal in (0, -1):
            with self.subTest(nominal=nominal):
                with self.assertRaises(ValueError):
                    self.dompet.bayar(nominal)
                self.assertEqual(self.dompet.saldo, 100000)

    def test_saldo_nol_ketika_bayar_tepat_saldo(self):
        self.assertEqual(self.dompet.bayar(100000), 0)

    def test_bayar_gagal_ketika_nominal_saldo_plus_satu(self):
        with self.assertRaisesRegex(ValueError, "Saldo tidak cukup"):
            self.dompet.bayar(100001)

    def test_saldo_tetap_ketika_bayar_gagal(self):
        with self.assertRaises(ValueError):
            self.dompet.bayar(200000)
        self.assertEqual(self.dompet.saldo, 100000)

    def test_skenario_saldo_akhir_ketika_top_up_dan_dua_kali_bayar(self):
        self.dompet.top_up(50000)
        self.dompet.bayar(30000)
        self.dompet.bayar(20000)
        self.assertEqual(self.dompet.saldo, 100000)

    def test_konstruktor_gagal_ketika_saldo_awal_negatif(self):
        with self.assertRaises(ValueError):
            DompetDigital(-1)

    def test_konstruktor_berhasil_ketika_saldo_awal_nol(self):
        self.assertEqual(DompetDigital(0).saldo, 0)


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestDompetDigital)
    hasil = unittest.TextTestRunner(verbosity=2).run(suite)
    print(f"Padanan unittest: {hasil.testsRun} test, "
          f"gagal={len(hasil.failures)} error={len(hasil.errors)}")
    assert hasil.testsRun >= 9 and hasil.wasSuccessful()
    print("SEMUA ASSERT LULUS.")
