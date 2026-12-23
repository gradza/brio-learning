# 449 Sorting dan Searching (review ronde 3): break-even 8.000 data + data berubah.
import math, random
random.seed(20261220)
data = list(range(20000, 28000)); random.shuffle(data)
targets = random.sample(data, 80) + [999999] * 20
random.shuffle(targets)

def linear(d, t):
    for i, x in enumerate(d):
        if x == t: return i, i + 1
    return -1, len(d)
def binary(d, t):
    lo, hi, c = 0, len(d) - 1, 0
    while lo <= hi:
        mid = (lo + hi) // 2; c += 1
        if d[mid] == t: return mid, c
        if t > d[mid]: lo = mid + 1
        else: hi = mid - 1
    return -1, c

terurut = sorted(data)
biaya_sort = len(data) * math.ceil(math.log2(len(data)))  # estimasi n*ceil(log2 n)
print(f"n=8000 estimasi biaya sorting={biaya_sort}")
print(f"{'k':>5} {'A linear':>10} {'B sort+binary':>14} pemenang")
menang_pertama = None
for k in (1, 2, 5, 10, 20, 50, 100):
    qs = targets[:k]
    a = sum(linear(data, t)[1] for t in qs)
    b = biaya_sort + sum(binary(terurut, t)[1] for t in qs)
    for t in qs: assert (linear(data, t)[0] >= 0) == (binary(terurut, t)[0] >= 0)
    if b < a and menang_pertama is None: menang_pertama = k
    print(f"{k:>5} {a:>10} {b:>14} {'B' if b < a else 'A'}")
print("k terkecil B menang (dari daftar uji):", menang_pertama)
assert menang_pertama is not None and menang_pertama <= 50

# Tantangan: 200 data baru tiap 10 pencarian -> sort ulang tiap 10 pencarian.
# Untuk 100 pencarian: 10x sorting vs 1x; titik impas bergeser jauh ke kanan.
for k in (50, 100, 500):
    qs = [targets[i % len(targets)] for i in range(k)]
    a = sum(linear(data, t)[1] for t in qs)
    sort_ulang = math.ceil(k / 10)
    b_statis = biaya_sort + sum(binary(terurut, t)[1] for t in qs)
    b_berubah = sort_ulang * biaya_sort + sum(binary(terurut, t)[1] for t in qs)
    print(f"k={k}: A={a} B statis={b_statis} B sort-ulang x{sort_ulang}={b_berubah}")
    assert b_berubah > b_statis
print("""Aturan keputusan: Pilih linear search bila pencarian sedikit, data kecil,
atau data berubah begitu sering sehingga sorting harus diulang terus. Pilih
sort+binary bila data besar, relatif stabil, dan jumlah pencarian melewati
titik impas biaya sorting. Semakin sering data berubah, semakin jauh titik
impas bergeser dan semakin menarik struktur indeks yang bisa diperbarui
inkremental seperti hash set atau B-tree.""")
print("449 r3 PASS: break-even terukur, hasil konsisten, pergeseran akibat data berubah ditunjukkan")
