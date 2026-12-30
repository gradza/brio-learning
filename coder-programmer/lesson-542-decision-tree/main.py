"""Decision tree dari nol: split terbaik menurut Gini impurity, kedalaman terbatas."""
from collections import Counter
def gini(labels):
    n=len(labels)
    return 1-sum((c/n)**2 for c in Counter(labels).values()) if n else 0
def best_split(rows):  # rows: (fitur..., label); coba semua fitur & ambang tengah
    best=None
    for f in range(len(rows[0])-1):
        values=sorted({r[f] for r in rows})
        for a,b in zip(values,values[1:]):
            t=(a+b)/2
            left=[r for r in rows if r[f]<=t]; right=[r for r in rows if r[f]>t]
            score=(len(left)*gini([r[-1] for r in left])+len(right)*gini([r[-1] for r in right]))/len(rows)
            if best is None or score<best[0]: best=(score,f,t,left,right)
    return best
def build(rows,depth=0,max_depth=3):
    labels=[r[-1] for r in rows]; majority=Counter(labels).most_common(1)[0][0]
    if len(set(labels))==1 or depth==max_depth: return ("daun",majority)
    _,f,t,left,right=best_split(rows)
    return ("simpul",f,t,build(left,depth+1,max_depth),build(right,depth+1,max_depth))
def predict(tree,row):
    while tree[0]=="simpul":
        _,f,t,left,right=tree; tree=left if row[f]<=t else right
    return tree[1]
if __name__=="__main__":
    # fitur: (jam_belajar, jam_tidur) -> lulus?
    data=[(1,8,0),(2,7,0),(3,6,0),(5,7,1),(6,8,1),(7,6,1),(8,7,1),(4,5,0)]
    tree=build(data)
    acc=sum(predict(tree,r)==r[-1] for r in data)/len(data)
    assert acc==1.0, (acc,tree)
    assert predict(tree,(9,7))==1 and predict(tree,(0,9))==0
    assert gini([0,0,1,1])==0.5 and gini([1,1,1])==0
    print("542 OK akurasi latih",acc,"pohon",tree)
