# Kontrak daftar pesanan + perubahan field tanpa mematahkan klien lama
def respons_v1(o): return {"id":o["id"],"total":o["total_rupiah"]}
def respons_v2(o): return {"id":o["id"],"total":o["total_rupiah"],"total_rupiah":o["total_rupiah"],"mata_uang":"IDR"}
def daftar(orders,page=1,per=2,status=None):
 f=[o for o in orders if status is None or o["status"]==status]
 s=(page-1)*per; return {"data":[respons_v2(o) for o in f[s:s+per]],"page":page,"total":len(f)}
def error(code,msg): return {"error":{"code":code,"message":msg}}
orders=[{"id":i,"total_rupiah":i*1000,"status":"lunas"} for i in range(1,6)]
r=daftar(orders,2,2,"lunas"); assert r["total"]==5 and r["data"][0]["total"]==3000
assert respons_v1(orders[0])["total"]==respons_v2(orders[0])["total"]  # field lama dipertahankan
assert set(error("VALIDASI","x"))=={"error"}
print("OK 454",r)
