# Decision tree satu level (stump): pilih ambang dengan impurity terendah
data=[(1,0),(2,0),(3,0),(8,1),(9,1),(10,1)]
def gini(labels):
    if not labels: return 0
    p=sum(labels)/len(labels); return 2*p*(1-p)
best=None
for t in [1.5,2.5,5.5,8.5,9.5]:
    kiri=[y for x,y in data if x<=t]; kanan=[y for x,y in data if x>t]
    skor=(len(kiri)*gini(kiri)+len(kanan)*gini(kanan))/len(data)
    if best is None or skor<best[1]: best=(t,skor)
assert best==(5.5,0.0), best
print("PASS review-542-r2 stump terbaik", best)
