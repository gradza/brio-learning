"""SEBELUM refactor (versi kotor) — L31 Clean Code, Putaran 1.

Satu fungsi panjang `t` yang mengerjakan semuanya sekaligus:
- nama ambigu (t, x, s, i), angka ajaib (100000, 0.9, 0.11) tanpa penjelasan,
- subtotal, diskon, dan pajak tercampur dalam satu blok.
Perilaku yang dipertahankan: total belanja = subtotal, diskon 10% jika
subtotal > Rp100.000, lalu ditambah PPN 11% dari total setelah diskon.
"""


def t(x):
    s = 0
    for i in x:
        s += i[0] * i[1]
    if s > 100000:
        s = s * 0.9
    s = s + s * 0.11
    return s


if __name__ == "__main__":
    belanja = [(50000, 2), (25000, 1), (10000, 3)]
    print("Total (versi kotor): Rp", t(belanja))
