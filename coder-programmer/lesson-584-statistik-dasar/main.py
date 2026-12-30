
# Statistik dasar: mean vs median vs sebaran, dan outlier yang menipu.
import statistics as st
def ringkas(data):
    urut=sorted(data)
    return {"n":len(data),"mean":st.mean(data),"median":st.median(data),
            "modus":st.mode(data),"min":min(data),"max":max(data),
            "pstdev":st.pstdev(data),
            "q1":st.quantiles(data,n=4)[0],"q3":st.quantiles(data,n=4)[2]}
if __name__=="__main__":
    gaji=[4,5,5,6,7,8,120]                       # juta, satu outlier pemilik
    r=ringkas(gaji)
    print({k:round(v,2) if isinstance(v,float) else v for k,v in r.items()})
    assert round(r["mean"],2)==22.14 and r["median"]==6 and r["modus"]==5
    assert r["mean"]>3*r["median"]                # mean tertarik outlier
    belajar=[30,45,30,60,45,90,30,60,45,120,30,45,60,30,90,45,60,30,45,75]  # 20 angka
    b=ringkas(belajar)
    print("belajar:",{k:round(v,2) if isinstance(v,float) else v for k,v in b.items()})
    assert b["n"]==20 and b["median"]==45 and b["min"]==30 and b["max"]==120
    assert b["q3"]-b["q1"]==30                    # IQR: sebaran tengah tanpa outlier
    respons=[120,130,125,140,135,5000]            # ms: rata-rata menyembunyikan p95 buruk
    assert st.mean(respons)>900 and st.median(respons)==132.5
    print("OK 584: mean 22.14 vs median 6 pada gaji ber-outlier")
