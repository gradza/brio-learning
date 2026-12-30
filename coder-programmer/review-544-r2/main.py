# Pattern Strategy: perilaku dapat ditukar tanpa if berantai
def diskon_member(h): return h*0.9
def diskon_tamu(h): return h
STRATEGI={"member":diskon_member,"tamu":diskon_tamu}
def checkout(harga, jenis): return STRATEGI[jenis](harga)
assert checkout(100000,"member")==90000 and checkout(100000,"tamu")==100000
print("PASS review-544-r2 strategy")
