def kalkulator(a, b, op):
    if not all(isinstance(x, (int, float)) for x in (a, b)): raise ValueError("argumen harus angka")
    return {"+": a + b, "-": a - b, "*": a * b}[op]
catatan = []
def catat(teks):
    if not isinstance(teks, str) or not teks.strip(): raise ValueError("catatan kosong")
    catatan.append(teks); return "tercatat"
ALAT = {"kalkulator": kalkulator, "catat": catat}
def agent(langkah, maks=5):
    hasil = []
    for nama, args in langkah[:maks]:  # batas langkah keras
        if nama not in ALAT: raise ValueError(f"alat tidak dikenal {nama}")
        hasil.append(ALAT[nama](*args))
    return hasil
assert agent([("kalkulator", (2, 3, "+")), ("catat", ("hasil 5",))]) == [5, "tercatat"]
try:
    agent([("kalkulator", ("x", 1, "+"))]); assert False
except ValueError: pass
assert len(agent([("catat", (str(i),)) for i in range(9)])) == 5  # terpotong batas
print("622 PASS loop agent validasi argumen + batas 5 langkah + allowlist alat")
