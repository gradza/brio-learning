
import pytest
from inventaris import Inventaris

@pytest.fixture
def inventaris():
    # scope function (default): objek baru tiap tes, mutasi tidak bocor
    return Inventaris({"pensil":10,"buku":3})

@pytest.mark.parametrize("operasi,nama,jumlah,sisa",[
    ("tambah","pensil",5,15),("tambah","pensil",1,11),("tambah","buku",2,5),
    ("ambil","pensil",4,6),("ambil","pensil",10,0),("ambil","buku",3,0),
    ("ambil","buku",1,2),("ambil","pensil",1,9),
],ids=["tambah-normal","tambah-satu","tambah-buku","ambil-normal",
       "ambil-sampai-habis","ambil-buku-habis","ambil-satu-dari-tiga","ambil-satu"])
def test_sukses(inventaris,operasi,nama,jumlah,sisa):
    hasil=getattr(inventaris,operasi)(nama,jumlah)
    assert hasil==sisa and inventaris.stok(nama)==sisa

def test_ambil_satu_dari_stok_satu(inventaris):
    inventaris.ambil("buku",2)
    assert inventaris.ambil("buku",1)==0

@pytest.mark.parametrize("operasi,nama,jumlah,jenis,pesan",[
    ("tambah","pensil",0,ValueError,"jumlah harus positif"),
    ("tambah","pensil",-2,ValueError,"jumlah harus positif"),
    ("ambil","pensil",0,ValueError,"jumlah harus positif"),
    ("ambil","pensil",11,ValueError,"stok tidak cukup"),
    ("ambil","penghapus",1,KeyError,"penghapus"),
    ("tambah","penghapus",1,KeyError,"penghapus"),
],ids=["tambah-nol","tambah-negatif","ambil-nol","ambil-melebihi-stok",
       "ambil-barang-asing","tambah-barang-asing"])
def test_gagal(inventaris,operasi,nama,jumlah,jenis,pesan):
    with pytest.raises(jenis,match=pesan):
        getattr(inventaris,operasi)(nama,jumlah)

def test_stok_barang_asing(inventaris):
    with pytest.raises(KeyError,match="penghapus"):
        inventaris.stok("penghapus")

def test_rangkaian_tambah_lalu_ambil(inventaris):
    inventaris.tambah("pensil",5)
    assert inventaris.ambil("pensil",7)==8
    assert inventaris.stok("pensil")==8 and inventaris.stok("buku")==3

def test_isolasi_mutasi(inventaris):
    inventaris.ambil("pensil",10)
    assert inventaris.stok("pensil")==0

def test_isolasi_tetap_awal(inventaris):
    assert inventaris.stok("pensil")==10 and inventaris.stok("buku")==3
