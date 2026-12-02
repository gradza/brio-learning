# V2 Pelajaran 4 — Python Dasar (lebih sulit dari Ronde 1)
# Ronde 1: if/elif/else inline + 3 nilai uji. Ronde 2: fungsi murni + validasi +
# 12 kasus uji otomatis (termasuk batas 80/60 dan input tidak valid).
import unittest


def klasifikasi_nilai(nilai):
    """Kembalikan pesan kelulusan untuk nilai 0-100.

    Aturan: >=80 'Lulus dengan baik', >=60 'Lulus', <60 'Belum lulus'.
    Di luar 0-100 atau bukan angka -> ValueError.
    """
    if isinstance(nilai, bool) or not isinstance(nilai, (int, float)):
        raise ValueError("nilai harus berupa angka")
    if nilai < 0 or nilai > 100:
        raise ValueError("nilai harus 0-100")
    if nilai >= 80:
        return "Lulus dengan baik"
    if nilai >= 60:
        return "Lulus"
    return "Belum lulus"


def proses(nama, nilai):
    if not nama or not nama.strip():
        raise ValueError("nama tidak boleh kosong")
    return f"{nama.strip()}: {klasifikasi_nilai(nilai)}"


class TestKlasifikasi(unittest.TestCase):
    def test_batas_atas(self):
        self.assertEqual(klasifikasi_nilai(100), "Lulus dengan baik")
        self.assertEqual(klasifikasi_nilai(80), "Lulus dengan baik")
        self.assertEqual(klasifikasi_nilai(79.9), "Lulus")

    def test_batas_tengah(self):
        self.assertEqual(klasifikasi_nilai(90), "Lulus dengan baik")
        self.assertEqual(klasifikasi_nilai(70), "Lulus")
        self.assertEqual(klasifikasi_nilai(60), "Lulus")
        self.assertEqual(klasifikasi_nilai(59.9), "Belum lulus")

    def test_batas_bawah(self):
        self.assertEqual(klasifikasi_nilai(50), "Belum lulus")
        self.assertEqual(klasifikasi_nilai(0), "Belum lulus")

    def test_tidak_valid(self):
        for buruk in (-1, 101, "90", None, True):
            with self.assertRaises(ValueError, msg=repr(buruk)):
                klasifikasi_nilai(buruk)

    def test_proses(self):
        self.assertEqual(proses("Rani", 90), "Rani: Lulus dengan baik")
        self.assertEqual(proses("  Budi  ", 70), "Budi: Lulus")
        with self.assertRaises(ValueError):
            proses("   ", 70)


if __name__ == "__main__":
    unittest.main(verbosity=2)
