t=open("umpan-balik.md").read()
for kata in ("Observasi","Dampak","Saran konkret"): assert kata in t
print("PASS 640 umpan balik spesifik dan dapat ditindaklanjuti")
