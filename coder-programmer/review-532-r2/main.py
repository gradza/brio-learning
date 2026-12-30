html = open("index.html").read()
assert html.count("ul.addEventListener('click'") == 1  # satu delegation
for token in ["preventDefault()", "textContent=nama", "trim()", "Daftar kosong", "data-filter"]:
    assert token in html, token
assert "innerHTML" not in html
print("532 r2 PASS delegation tunggal, textContent, filter+penghitung+pesan kosong (verifikasi struktural; uji klik browser tidak dijalankan)")
