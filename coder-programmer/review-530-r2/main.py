def hitung_subtotal(harga): return sum(harga)
def hitung_diskon(subtotal): return subtotal * 0.10 if subtotal >= 100000 else 0
def hitung_total(subtotal, diskon, pajak): return (subtotal - diskon) * (1 + pajak)
def format_struk(harga, subtotal, diskon, total):
    return f"item={len(harga)} subtotal={subtotal:.0f} diskon={diskon:.0f} total={total:.0f}"
def kasir(harga, pajak=0.11):
    s = hitung_subtotal(harga); d = hitung_diskon(s); t = hitung_total(s, d, pajak)
    return format_struk(harga, s, d, t), t
assert kasir([])[1] == 0
assert abs(kasir([100000])[1] - 90000 * 1.11) < 1e-6
assert abs(kasir([50000])[1] - 50000 * 1.11) < 1e-6
print("530 r2 PASS", kasir([60000, 50000])[0])
