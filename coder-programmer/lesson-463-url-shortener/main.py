ALF="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
def encode(n):
 s=""
 while n: n,r=divmod(n,62); s=ALF[r]+s
 return s or "0"
def decode(s):
 n=0
 for ch in s: n=n*62+ALF.index(ch)
 return n
store={}
for i,url in enumerate(["https://a.id","https://b.id"],1): store[encode(i)]=url
assert decode(encode(123456789))==123456789 and 62**6==56800235584
est=100_000_000*(6+50)  # byte kasar kode+url
print("OK 463 kombinasi 62^6=",62**6,"estimasi byte",est,"pilih 302 agar klik terukur")
