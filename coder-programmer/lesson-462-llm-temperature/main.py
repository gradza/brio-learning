import math,random,collections
logits={"ya":2.0,"mungkin":1.0,"tidak":0.0}
def sampel(temp,n,seed=7):
 rng=random.Random(seed); kata=list(logits)
 w=[math.exp(logits[k]/temp) for k in kata]; tot=sum(w); p=[x/tot for x in w]
 return collections.Counter(rng.choices(kata,p, k=n))
rendah=sampel(0.2,200); tinggi=sampel(1.0,200)
print("T0.2",rendah,"T1.0",tinggi)
assert rendah["ya"]>tinggi["ya"]  # temperature rendah lebih konsisten
print("OK 462 temperature tinggi = pilihan token lebih acak")
