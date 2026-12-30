# Clean code: fungsi kecil satu tugas + nama menjelaskan maksud
def harga_setelah_diskon(harga, persen):
    if not 0<=persen<=100: raise ValueError("persen 0..100")
    return harga*(100-persen)/100
def format_rupiah(nilai): return f"Rp{nilai:,.0f}".replace(",",".")
assert harga_setelah_diskon(200000,25)==150000
assert format_rupiah(150000)=="Rp150.000"
print("PASS review-543-r2 fungsi kecil bernama jelas")
