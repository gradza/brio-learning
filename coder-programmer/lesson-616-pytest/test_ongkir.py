import pytest
from ongkir import ongkir

@pytest.fixture
def tarif_dasar():
    return 9000

@pytest.mark.parametrize("berat,harap", [(0, 0), (1, 10000), (5, 14000), (9, 18000), (10, 0), (25, 0)])
def test_ongkir(berat, harap):
    assert ongkir(berat) == harap

def test_tarif_dasar(tarif_dasar):
    assert ongkir(1) == tarif_dasar + 1000
