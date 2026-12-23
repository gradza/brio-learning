"""488 pytest.
PENGGANTI JUJUR: pytest TIDAK terinstal di lingkungan ini. Artefak
test_password.py gaya pytest (parametrize + raises) tetap ditulis; main.py
ini runner padanan (unittest + tabel kasus sama) yang benar-benar dieksekusi."""
import unittest

def validate_password(pw):
    if not isinstance(pw, str): raise TypeError("kata sandi harus str")
    if len(pw) < 8: return False, "minimal 8 karakter"
    if not any(c.isdigit() for c in pw): return False, "wajib ada angka"
    if not any(c.isupper() for c in pw): return False, "wajib ada huruf besar"
    if not any(c.islower() for c in pw): return False, "wajib ada huruf kecil"
    return True, "ok"

# tabel kasus SAMA dengan parametrize di test_password.py (8 kasus)
CASES = [
    ("Abcdefg1", True), ("abcdefg1", False), ("ABCDEFG1", False),
    ("Abcdefgh", False), ("Ab1", False), ("", False),
    ("KataSandi123", True), ("12345678", False),
]

class TestPassword(unittest.TestCase):
    def test_tabel_kasus(self):
        for pw, expected in CASES:
            with self.subTest(pw=pw):
                self.assertEqual(validate_password(pw)[0], expected)
    def test_raises_type_error(self):
        with self.assertRaises(TypeError):
            validate_password(12345678)

if __name__ == "__main__":
    for pw, expected in CASES:
        ok, reason = validate_password(pw)
        assert ok == expected, (pw, ok, reason)
        print(f"  {pw!r:16} -> valid={ok} ({reason})")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestPassword)
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    assert result.wasSuccessful() and result.testsRun == 2
    print(f"{len(CASES)} kasus tabel + raises lulus via unittest (padanan pytest)")
    print("OK 488 artefak pytest ada; eksekusi nyata via runner padanan unittest")
