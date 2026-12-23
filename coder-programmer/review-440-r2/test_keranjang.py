# 440 - Tes gaya pytest untuk KeranjangBelanja (ARTEFAK).
# KEJUJURAN PENGGANTI: pytest TIDAK terinstal di lingkungan ini, jadi berkas ini
# TIDAK dijalankan dengan pytest. Kasus yang sama persis dijalankan hijau lewat
# padanan unittest/manual di main.py.
import pytest

from keranjang import KeranjangBelanja


@pytest.fixture
def keranjang():
    # Fixture function-scope: tiap tes menerima keranjang baru yang kosong.
    return KeranjangBelanja()


def test_keranjang_baru_kosong(keranjang):
    assert keranjang.total() == 0
    assert keranjang.total_setelah_diskon() == 0


@pytest.mark.parametrize("total_belanja, diharapkan", [
    (99_999, 99_999),        # di bawah 100rb: diskon 0%
    (100_000, 90_000),       # batas bawah diskon 10%
    (499_999, 449_999.1),    # batas atas diskon 10%
    (500_000, 400_000),      # batas bawah diskon 20%
])
def test_diskon_batas(keranjang, total_belanja, diharapkan):
    keranjang.tambah("barang", total_belanja, 1)
    assert keranjang.total() == total_belanja
    assert keranjang.total_setelah_diskon() == pytest.approx(diharapkan)


def test_harga_tidak_valid(keranjang):
    with pytest.raises(ValueError, match="harga harus > 0"):
        keranjang.tambah("barang", 0, 1)
    with pytest.raises(ValueError, match="harga harus > 0"):
        keranjang.tambah("barang", -5_000, 1)


def test_jumlah_tidak_valid(keranjang):
    with pytest.raises(ValueError, match="jumlah harus > 0"):
        keranjang.tambah("barang", 10_000, 0)
    with pytest.raises(ValueError, match="jumlah harus > 0"):
        keranjang.tambah("barang", 10_000, -2)


def test_hapus_tidak_ada(keranjang):
    with pytest.raises(KeyError):
        keranjang.hapus("tidak-ada")


def test_isolasi_fixture_mengisi(keranjang):
    # Mengisi keranjang di tes ini tidak boleh bocor ke tes berikutnya.
    keranjang.tambah("beras", 60_000, 2)
    assert keranjang.total() == 120_000


def test_isolasi_fixture_tetap_kosong(keranjang):
    assert keranjang.total() == 0


def test_urutan_operasi(keranjang):
    keranjang.tambah("beras", 60_000, 2)     # 120.000
    keranjang.tambah("minyak", 40_000, 1)    # +40.000 = 160.000
    assert keranjang.total() == 160_000
    assert keranjang.total_setelah_diskon() == pytest.approx(144_000)  # diskon 10%
    keranjang.hapus("minyak")                # kembali 120.000
    assert keranjang.total() == 120_000
    keranjang.tambah("gula", 380_000, 1)     # 500.000 -> diskon 20%
    assert keranjang.total() == 500_000
    assert keranjang.total_setelah_diskon() == pytest.approx(400_000)
    keranjang.hapus("beras")
    keranjang.hapus("gula")
    assert keranjang.total() == 0
