import math, re
from collections import Counter
dokumen=["kucing tidur di sofa","anjing bermain di taman","kucing bermain di taman",
         "kucing makan ikan di dapur","anjing tidur di kandang"]
token=[re.findall(r"[a-z]+",d) for d in dokumen]
vocab=sorted({t for d in token for t in d})
df=Counter(t for d in token for t in set(d))
def tfidf(d):
    c=Counter(d); out={}
    for t in vocab:
        tf=c.get(t,0)/len(d)
        idf=math.log((1+len(dokumen))/(1+df[t]))+1  # smooth idf ala sklearn
        out[t]=tf*idf
    return out
for i,d in enumerate(token):
    v=tfidf(d); top=max(v,key=v.get)
    print(f"dok{i+1} teratas: {top}={v[top]:.3f} | di={v['di']:.3f}")
    assert v[top]>v["di"]  # kata di semua dokumen kalah dari kata khas
print("574 PASS TF-IDF manual; 'di' (semua dok) bobot rendah")
