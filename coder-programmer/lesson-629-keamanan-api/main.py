# IDOR: otorisasi per objek, bukan sekadar login
PESANAN={1:{"pemilik":"ani","total":50000},2:{"pemilik":"budi","total":75000}}
def ambil_pesanan(pengguna, pid):
    p=PESANAN.get(pid)
    if p is None: return 404, None
    if p["pemilik"]!=pengguna: return 403, None
    return 200, p
assert ambil_pesanan("ani",1)[0]==200
assert ambil_pesanan("ani",2)[0]==403
assert ambil_pesanan("ani",99)[0]==404
print("PASS 629 otorisasi per objek menolak IDOR")
