def linear(a,t):
 c=0
 for i,x in enumerate(a):
  c+=1
  if x==t: return i,c
 return -1,c
def binary(a,t):
 lo,hi,c=0,len(a)-1,0
 while lo<=hi:
  c+=1; m=(lo+hi)//2
  if a[m]==t: return m,c
  if t>a[m]: lo=m+1
  else: hi=m-1
 return -1,c
a=list(range(0,2000,2))  # 1000 terurut
for t in [0,1000,1998,999]:
 print(t,"linear",linear(a,t),"binary",binary(a,t))
assert binary(a,1000)[1]<=10 and linear(a,1998)[1]==1000
assert binary(a,999)[0]==-1
print("OK 449: binary menang di data terurut besar; linear cocok data kecil/tak terurut")
