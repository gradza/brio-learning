# 449 Sorting dan Searching (review ronde 2): titik impas linear vs sort+binary.
import math, random
random.seed(449)
katalog = list(range(10000, 15000)); random.shuffle(katalog)  # 5.000 ID unik belum terurut
pool = random.sample(katalog, 200) + [999999, 888888, 777777]  # campuran ada/tidak ada

def linear(data, target):
    for i, x in enumerate(data):
        if x == target: return i, i + 1
    return -1, len(data)

def binary(data, target):
    lo, hi, comp = 0, len(data) - 1, 0
    while lo <= hi:
        mid = (lo + hi) // 2; comp += 1
        if data[mid] == target: return mid, comp
        if target > data[mid]: lo = mid + 1
        else: hi = mid - 1
    return -1, comp

terurut = sorted(katalog)
biaya_sort = round(len(katalog) * math.log2(len(katalog)))  # perkiraan perbandingan sort
print(f"n={len(katalog)} perkiraan biaya sorting satu kali ~{biaya_sort} perbandingan")
print(f"{'query':>6} {'linear total':>13} {'binary total':>13} {'sort+binary':>12}")
hasil = {}
for q in (1, 5, 10, 50, 300):
    queries = [pool[i % len(pool)] for i in range(q)]
    lin = sum(linear(katalog, t)[1] for t in queries)
    bin_ = sum(binary(terurut, t)[1] for t in queries)
    hasil[q] = (lin, bin_, biaya_sort + bin_)
    print(f"{q:>6} {lin:>13} {bin_:>13} {biaya_sort + bin_:>12}")
    # kebenaran hasil kedua strategi sama (ada/tidak ada)
    for t in queries:
        assert (linear(katalog, t)[0] >= 0) == (binary(terurut, t)[0] >= 0)

def binary_first(data, target):
    lo, hi, ans = 0, len(data) - 1, -1
    while lo <= hi:
        mid = (lo + hi) // 2
        if data[mid] == target:
            ans = mid; hi = mid - 1  # lanjut ke kiri, jangan berhenti
        elif target > data[mid]: lo = mid + 1
        else: hi = mid - 1
    return ans

dup = [1, 3, 5, 5, 5, 5, 9, 12]
assert binary_first(dup, 5) == 2 and binary_first(dup, 9) == 6 and binary_first(dup, 7) == -1
print("kemunculan pertama 5 di", dup, "-> indeks", binary_first(dup, 5))
assert hasil[1][0] < hasil[1][2]      # 1 query: linear menang (sort belum terbayar)
assert hasil[300][2] < hasil[300][0]  # 300 query: sort+binary menang jauh
print("""Kesimpulan: Untuk satu query, linear search lebih masuk akal karena biaya
mengurutkan 5.000 item (~61 ribu perbandingan) jauh melebihi satu pemindaian.
Titik impas tercapai kira-kira pada puluhan query (antara 10 dan 50 pada
tabel, sekitar 25 menurut rata-rata per query), ketika akumulasi pemindaian
linear mulai melewati biaya sorting satu kali ditambah binary search yang murah.
Semakin banyak query, biaya sorting yang tetap teramortisasi sehingga strategi B
semakin unggul, seperti terlihat pada 300 query. Linear cocok untuk data kecil,
query jarang, atau data yang sering berubah. Sort+binary cocok untuk katalog
relatif stabil yang dicari berulang kali. Jika data berubah terus, struktur
indeks seperti hash set atau database index biasanya lebih tepat lagi.""")
print("449 r2 PASS: titik impas terukur, hasil kedua strategi konsisten, first-occurrence benar")
