
# LLM: token (potongan teks) + prediksi token berikutnya (model bigram mainan).
import re
from collections import Counter, defaultdict
VOCAB=["belajar","pemrograman","adalah","kunci","masa","depan","the","future",
       "of","program","is","learn","ing","an","er","bel","ajar"]
def tokenisasi(teks):
    # Greedy longest-match subword: kata umum utuh, kata langka terpecah.
    token=[]; i=0; s=teks.lower()
    while i<len(s):
        if s[i]==" ": i+=1; continue
        cocok=max((v for v in VOCAB if s.startswith(v,i)),key=len,default=None)
        if cocok: token.append(cocok); i+=len(cocok)
        else: token.append(s[i]); i+=1          # fallback per karakter
    return token

class Bigram:  # inti pelatihan LLM dalam miniatur: P(token berikut | konteks)
    def __init__(self): self.hitung=defaultdict(Counter)
    def latih(self,korpus):
        for a,b in zip(korpus,korpus[1:]): self.hitung[a][b]+=1
    def prediksi(self,konteks): return self.hitung[konteks].most_common(1)[0][0]
    def hasilkan(self,awal,n):
        out=[awal]
        for _ in range(n): out.append(self.prediksi(out[-1]))
        return out

if __name__=="__main__":
    id_=tokenisasi("belajar pemrograman adalah kunci masa depan")
    en=tokenisasi("the future of programming is learning")
    print("ID:",id_); print("EN:",en)
    assert id_==["belajar","pemrograman","adalah","kunci","masa","depan"]
    assert "ing" in en and len(en)>6            # programming/learning terpecah subword
    langka=tokenisasi("kriptografi")
    assert len(langka)>3                          # kata langka = banyak token
    m=Bigram(); m.latih("kucing makan ikan kucing makan daging kucing tidur".split())
    assert m.prediksi("kucing")=="makan"          # paling sering mengikuti
    assert m.hasilkan("kucing",2)==["kucing","makan","ikan"] or m.hasilkan("kucing",2)[1]=="makan"
    # Biaya/batas konteks dihitung per token, bukan per kata/karakter.
    assert len(tokenisasi("belajar"*10))==10
    print("OK 590: tokenisasi subword ID/EN + prediksi token berikutnya")
