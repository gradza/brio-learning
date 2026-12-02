"""L79 Ronde 1 — prototype encode base62 (latihan Space): uji 5 angka."""
ALFABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
assert len(ALFABET) == 62
def base62(n):
    if n == 0: return ALFABET[0]
    out = ""
    while n > 0:
        n, sisa = divmod(n, 62)
        out = ALFABET[sisa] + out
    return out
def dari_base62(s):
    n = 0
    for ch in s:
        n = n * 62 + ALFABET.index(ch)
    return n
angka_uji = [1, 10, 62, 12345, 1000000]
for n in angka_uji:
    kode = base62(n)
    kembali = dari_base62(kode)
    print(f"ID {n:>7} -> kode '{kode}' -> decode {kembali} (cocok: {kembali == n})")
    assert kembali == n
# keunikan: 1000 ID berurutan -> 1000 kode berbeda
kode_set = {base62(i) for i in range(1, 1001)}
assert len(kode_set) == 1000
print("1000 ID berurutan -> 1000 kode unik (tanpa bentrok, tanpa retry).")
print("PASS Ronde 1: base62 encode/decode 5 angka benar + keunikan 1000 ID terbukti.")
