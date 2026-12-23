import pytest
from diskon import total_setelah_diskon

@pytest.fixture
def keranjang_contoh():
    return [{"nama":"buku","harga":60_000,"qty":1},
            {"nama":"tas","harga":40_000,"qty":1}]

def subtotal(keranjang):
    return sum(i["harga"]*i["qty"] for i in keranjang)

def test_integrasi_keranjang(keranjang_contoh):
    assert subtotal(keranjang_contoh) == 100_000
    assert total_setelah_diskon(subtotal(keranjang_contoh)) == 95_000
    assert total_setelah_diskon(subtotal(keranjang_contoh), "MEMBER") == 90_000

def test_isolasi_ubah(keranjang_contoh):
    keranjang_contoh.append({"nama":"extra","harga":1,"qty":1})
    assert len(keranjang_contoh) == 3

def test_isolasi_tetap_awal(keranjang_contoh):
    assert len(keranjang_contoh) == 2  # fixture baru tiap tes

@pytest.mark.parametrize("sub,kode,harap", [
    (0,None,0),(99_999,None,99_999),(100_000,None,95_000),
    (499_999,None,474_999),(500_000,None,450_000),
    (100_000,"MEMBER",90_000),(500_000,"MEMBER",425_000),
    (50_000,"MEMBER",47_500),(250_000,None,237_500),
], ids=["nol","di-bawah-100rb","tepat-100rb","di-bawah-500rb","tepat-500rb",
        "100rb-member","500rb-member","kecil-member","tengah-tanpa-promo"])
def test_kasus_normal(sub, kode, harap):
    assert total_setelah_diskon(sub, kode) == harap

@pytest.mark.parametrize("sub,kode,pesan", [
    (-1,None,"subtotal tidak boleh negatif"),
    (-100_000,"MEMBER","subtotal tidak boleh negatif"),
    (100_000,"HEMAT","kode promo tidak dikenal"),
], ids=["negatif-kecil","negatif-member","promo-asing"])
def test_tidak_valid(sub, kode, pesan):
    with pytest.raises(ValueError, match=pesan):
        total_setelah_diskon(sub, kode)
