def ringkas_nilai(nilai):
    if not nilai: return {"jumlah":0,"rata":0.0,"tertinggi":None,"lulus":[]}
    return {"jumlah":len(nilai),"rata":sum(nilai)/len(nilai),
            "tertinggi":max(nilai),"lulus":[n for n in nilai if n>=70]}
def rapikan_nama(teks):
    return " ".join(w.capitalize() for w in teks.strip().split())
if __name__=="__main__":
    r=ringkas_nilai([70,85,90,65,100])
    assert r["rata"]==82.0 and r["tertinggi"]==100 and r["lulus"]==[70,85,90,100]
    assert ringkas_nilai([])["jumlah"]==0
    assert rapikan_nama("  brio   belajar  CODING ")=="Brio Belajar Coding"
    print("417 OK",r,rapikan_nama("  brio   belajar  CODING "))
