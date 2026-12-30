t=open("CATATAN-STATE.md").read()
for kata in ("Server","Klien","URL","features/"): assert kata in t
print("PASS 628 peta kepemilikan state lengkap")
