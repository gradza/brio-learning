def maks(a): return max(a)  # O(n) waktu O(1) ruang
def pasangan(a): return [(a[i],a[j]) for i in range(len(a)) for j in range(i+1,len(a))]  # O(n^2), ruang O(n^2)
def binary(a,t):
 lo,hi=0,len(a)-1
 while lo<=hi:
  m=(lo+hi)//2
  if a[m]==t: return m
  lo,hi=(m+1,hi) if t>a[m] else (lo,m-1)
 return -1  # O(log n) O(1)
for n in [100,200,400,800]:
 a=list(range(n)); print(n,"pasangan",len(pasangan(a)),"maks",maks(a))
assert len(pasangan(list(range(800))))==800*799//2
# loop n x lookup set O(1) rata-rata = O(n)
assert sum(1 for x in range(1000) if x in set(range(0,1000,2)))==500
print("OK 450")
