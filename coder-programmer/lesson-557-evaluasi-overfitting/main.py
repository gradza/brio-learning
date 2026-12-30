import random
# Decision tree dari nol (stdlib; sklearn tidak terpasang).
# Data: pola sejati y = 1 bila x0+x1 > 1, plus noise label 10%.
random.seed(42)
data=[]
for _ in range(400):
    x=[random.random(),random.random()]
    y=1 if x[0]+x[1]>1 else 0
    if random.random()<0.10: y=1-y
    data.append((x,y))
random.shuffle(data); latih,uji=data[:300],data[300:]
class Node:
    __slots__=("pred","feat","thr","left","right")
def mayoritas(rows): return 1 if sum(y for _,y in rows)*2>=len(rows) else 0
def gini(rows):
    if not rows: return 0
    p=sum(y for _,y in rows)/len(rows); return 2*p*(1-p)
def bangun(rows,depth,max_depth):
    n=Node(); n.pred=mayoritas(rows); n.feat=None
    if depth==max_depth or gini(rows)==0 or len(rows)<4: return n
    best=None
    for f in range(2):
        for thr in sorted(set(x[f] for x,_ in rows))[::5]:
            L=[r for r in rows if r[0][f]<=thr]; R=[r for r in rows if r[0][f]>thr]
            if not L or not R: continue
            skor=(len(L)*gini(L)+len(R)*gini(R))/len(rows)
            if best is None or skor<best[0]: best=(skor,f,thr,L,R)
    if best is None: return n
    _,n.feat,n.thr,L,R=best
    n.left=bangun(L,depth+1,max_depth); n.right=bangun(R,depth+1,max_depth)
    return n
def prediksi(n,x):
    while n.feat is not None: n=n.left if x[n.feat]<=n.thr else n.right
    return n.pred
def skor(model,rows): return sum(prediksi(model,x)==y for x,y in rows)/len(rows)
hasil={}
for md in [1,3,5,None]:
    m=bangun(latih,0,md if md is not None else 99)
    hasil[md]=(skor(m,latih),skor(m,uji))
    print(f"max_depth={md}: latih={hasil[md][0]:.3f} uji={hasil[md][1]:.3f}")
assert hasil[None][0] > hasil[3][0]          # pohon dalam menghafal latih
assert hasil[None][0]-hasil[None][1] > hasil[3][0]-hasil[3][1]  # gap overfit lebih besar
# Akurasi menyesatkan di data tak seimbang: 99% bukan-spam
y=[0]*99+[1]; assert sum(1 for v in y if v==0)/len(y)==0.99  # selalu 0 -> akurasi .99, recall spam 0
print("557 OK overfitting terlihat dari gap latih-vs-uji")
