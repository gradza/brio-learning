"""Test pytest-idiomatik; juga bisa jalan sebagai skrip (pytest tak terinstal di VM).

Bila pytest tersedia: `pytest test_ongkir.py`. Tanpa pytest, shim kecil di
bawah menyediakan parametrize/fixture/raises secukupnya agar test yang sama
tetap dieksekusi dan gagal bila ada regresi — bukan test yang dilewati.
"""
import contextlib
try:
    import pytest
except ModuleNotFoundError:
    class _Mark:
        def parametrize(self, _nama, kasus):
            def deco(fn): fn._kasus = kasus; return fn
            return deco
    class _Pytest:
        mark = _Mark()
        @staticmethod
        def fixture(fn): fn._fixture = True; return fn
        @staticmethod
        @contextlib.contextmanager
        def raises(exc):
            try:
                yield
            except exc:
                return
            raise AssertionError(f"tidak menimbulkan {exc.__name__}")
    pytest = _Pytest()

from ongkir import ongkos_kirim

@pytest.fixture
def tarif_dasar():
    return 9000

@pytest.mark.parametrize("berat,harap", [
    (0, 0), (0.5, 9000), (1, 9000), (1.1, 18000),
    (5, 18000), (6, 22000), (100, 398000),
])
def test_ongkos_kirim(berat, harap):
    assert ongkos_kirim(berat) == harap

def test_batas_dasar(tarif_dasar):
    assert ongkos_kirim(1) == tarif_dasar

def test_negatif_error():
    with pytest.raises(ValueError):
        ongkos_kirim(-1)

if __name__ == "__main__":
    n = 0
    for berat, harap in test_ongkos_kirim._kasus:
        test_ongkos_kirim(berat, harap); n += 1
    test_batas_dasar(tarif_dasar()); test_negatif_error(); n += 2
    print(f"440 OK {n} test ongkir lulus (nol, batas 1/5 kg, besar 100 kg, negatif error)")
