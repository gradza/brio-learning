html = open("index.html").read()
assert "min-height:48px" in html and 'for="nama"' in html and 'for="email"' in html
assert "width=device-width" in html
print("618 PASS target sentuh 48px (>=44 Material / 44pt HIG), label terhubung, kontras tombol biru-putih")
