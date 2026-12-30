
# Desain API: handler in-memory /api/v1/buku dengan pagination + error konsisten.
BUKU=[{"id":i,"judul":f"Buku {i}","penulis":"Anon"} for i in range(1,26)]
def daftar(page=1,limit=20):
    page=max(1,page); limit=min(50,max(1,limit))       # batasi limit maksimum
    awal=(page-1)*limit
    return {"data":BUKU[awal:awal+limit],
            "meta":{"page":page,"limit":limit,"total":len(BUKU)}}
def buat(payload):
    if not payload.get("judul"):
        return 422,{"error":{"kode":"VALIDASI","pesan":"judul wajib diisi"}}
    baru={"id":len(BUKU)+1,"judul":payload["judul"],"penulis":payload.get("penulis","")}
    BUKU.append(baru); return 201,{"data":baru}
def ambil(id_):
    for b in BUKU:
        if b["id"]==id_: return 200,{"data":b}
    return 404,{"error":{"kode":"TIDAK_DITEMUKAN","pesan":f"buku {id_} tidak ada"}}
def breaking(perubahan):
    aman={"tambah_field_opsional","tambah_endpoint","tambah_dokumentasi"}
    rusak={"ganti_nama_field","hapus_field","ubah_tipe_field","wajibkan_field_baru"}
    if perubahan in rusak: return True
    if perubahan in aman: return False
    raise ValueError(perubahan)

if __name__=="__main__":
    r=daftar(page=2,limit=10)
    assert [b["id"] for b in r["data"]]==list(range(11,21)) and r["meta"]["total"]==25
    assert daftar(limit=9999)["meta"]["limit"]==50      # dibatasi
    assert daftar(page=0)["meta"]["page"]==1
    assert buat({})[0]==422 and buat({"judul":"Baru"})[0]==201
    assert ambil(999)[0]==404 and ambil(1)[1]["data"]["judul"]=="Buku 1"
    assert breaking("ganti_nama_field") and not breaking("tambah_field_opsional")
    print("OK 582: pagination+meta, 201/404/422 konsisten, klasifikasi breaking")
