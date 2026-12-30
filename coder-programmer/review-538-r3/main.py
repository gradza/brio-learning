# Routing deklaratif: URL -> layar + parameter, termasuk rute tak dikenal
import re
ROUTES=[(r"^/$","home"),(r"^/produk/(\d+)$","detail"),(r"^/keranjang$","cart")]
def resolve(url):
    for pat,name in ROUTES:
        m=re.match(pat,url)
        if m: return name, m.groups()
    return "404", ()
assert resolve("/")==("home",())
assert resolve("/produk/7")==("detail",("7",))
assert resolve("/tidak-ada")==("404",())
print("PASS review-538-r3 routing deklaratif")
