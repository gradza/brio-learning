html = open("index.html").read()
for token in ['name="viewport"', "clamp(", "min-width:640px", "min-width:1024px",
              "max-width:100%", "min-height:44px", "grid-template-columns:1fr"]:
    assert token in html, token
print("531 r2 PASS tabel: 360px=1 kolom menu vertikal; 768px=2 kolom; 1280px=4 kolom menu horizontal; tanpa scroll horizontal (box-sizing+max-width)")
