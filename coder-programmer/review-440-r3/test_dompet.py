# Test gaya pytest untuk DompetDigital (>=9 test, arrange-act-assert).
# KEJUJURAN: pytest tidak terinstal di lingkungan ini, jadi berkas ini TIDAK
# dijalankan dengan pytest; main.py menjalankan padanan unittest-nya.
import pytest

from dompet import DompetDigital


@pytest.fixture
def dompet():
    # Fixture saldo 100000: tiap test menerima instans baru (isolasi).
    return DompetDigital(100000)


def test_saldo_awal_terisi_ketika_dibuat_dengan_100000(dompet):
    # arrange: fixture; act: baca saldo; assert:
    assert dompet.saldo == 100000


def test_saldo_bertambah_ketika_top_up_positif(dompet):
    # arrange: fixture 100000
    # act
    hasil = dompet.top_up(50000)
    # assert
    assert hasil == 150000 and dompet.saldo == 150000


def test_isolasi_fixture_ketika_test_lain_mengubah_saldo(dompet):
    # Test ini mengubah saldo; test lain tetap mulai dari 100000 (isolasi).
    dompet.bayar(100000)
    assert dompet.saldo == 0


@pytest.mark.parametrize("nominal", [0, -1])
def test_top_up_gagal_ketika_nominal_tidak_positif(dompet, nominal):
    with pytest.raises(ValueError):
        dompet.top_up(nominal)
    assert dompet.saldo == 100000


@pytest.mark.parametrize("nominal", [0, -1])
def test_bayar_gagal_ketika_nominal_tidak_positif(dompet, nominal):
    with pytest.raises(ValueError):
        dompet.bayar(nominal)
    assert dompet.saldo == 100000


def test_saldo_nol_ketika_bayar_tepat_saldo(dompet):
    # Batas: bayar tepat saldo berhasil dan menyisakan 0.
    assert dompet.bayar(100000) == 0


def test_bayar_gagal_ketika_nominal_saldo_plus_satu(dompet):
    # Batas: saldo + 1 gagal dengan pesan persis soal.
    with pytest.raises(ValueError, match="Saldo tidak cukup"):
        dompet.bayar(100001)


def test_saldo_tetap_ketika_bayar_gagal(dompet):
    # Invarian: pembayaran gagal tidak mengubah saldo.
    with pytest.raises(ValueError):
        dompet.bayar(200000)
    assert dompet.saldo == 100000


def test_skenario_saldo_akhir_ketika_top_up_dan_dua_kali_bayar(dompet):
    dompet.top_up(50000)
    dompet.bayar(30000)
    dompet.bayar(20000)
    assert dompet.saldo == 100000


def test_konstruktor_gagal_ketika_saldo_awal_negatif():
    with pytest.raises(ValueError):
        DompetDigital(-1)


def test_konstruktor_berhasil_ketika_saldo_awal_nol():
    assert DompetDigital(0).saldo == 0
