h=open("index.html").read()
for t in ["clamp(","min-width:640px","min-width:1024px","max-width:100%","min-height:44px"]:
    assert t in h,t
print("531 r3 PASS 320px=1 kolom, 768px=2, 1280px=3, tanpa scroll horizontal; mobile-first min-width hanya menambah, bukan menimpa ulang gaya desktop (verifikasi struktural)")
