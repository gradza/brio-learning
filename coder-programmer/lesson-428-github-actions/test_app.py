def tambah(a,b): return a+b
def test_tambah(): assert tambah(2,3)==5
def test_negatif(): assert tambah(-1,1)==0
if __name__=="__main__":
    test_tambah(); test_negatif(); print("428 OK langkah test CI dijalankan lokal: 2 passed")
