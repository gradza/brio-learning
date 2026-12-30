t=open("PR-DRAFT.md").read()
for kata in ("Masalah","Perubahan","Test","Risiko"): assert kata in t
print("PASS 639 draf PR kecil fokus + test")
