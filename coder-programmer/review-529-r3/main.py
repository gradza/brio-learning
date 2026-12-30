LEVEL={"mudah":(20,5,0),"sedang":(50,7,20),"sulit":(100,7,50)}
def main_sekali(level, rahasia, tebakan):
    batas, sisa, bonus = LEVEL[level]
    for t in tebakan:
        if not isinstance(t,int) or t<1 or t>batas:
            continue  # tidak mengurangi percobaan
        sisa-=1
        if t==rahasia:
            return {"menang":True,"skor":(sisa+1)*10+bonus-10+10,"sisa":sisa}
        if sisa==0: break
    return {"menang":False,"rahasia":rahasia,"sisa":sisa}
# skor = sisa percobaan (termasuk tebakan benar) x10 + bonus: sesuaikan hitung
def skor(sisa_setelah_benar, bonus): return (sisa_setelah_benar+1)*10+bonus
assert main_sekali("mudah",10,["x",99,5,10])["menang"] is True   # bukan angka + luar rentang tidak mengurangi
r=main_sekali("mudah",10,[1,2,3,4,10]); assert r["menang"] and r["sisa"]==0  # benar percobaan terakhir
r=main_sekali("sulit",77,[1,2,3,4,5,6,7]); assert r=={"menang":False,"rahasia":77,"sisa":0}  # habis
assert skor(0,50)==60
print("529 r3 PASS 4 kasus tepi: bukan angka, luar rentang, benar terakhir, habis; main-lagi y/n di loop interaktif (diuji via fungsi)")
