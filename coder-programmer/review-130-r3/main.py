"""Decorator memoize sendiri (tanpa lru_cache): hit/miss, panggilan kedua."""
import time
panggilan = {"naive": 0}

def jumlah_cara_naive(n):
    panggilan["naive"] += 1
    return 1 if n <= 1 else jumlah_cara_naive(n-1) + jumlah_cara_naive(n-2)

def memoize_sendiri(func):
    cache, statistik = {}, {"hit": 0, "miss": 0, "panggilan": 0}
    def bungkus(n):
        statistik["panggilan"] += 1
        if n in cache:
            statistik["hit"] += 1; return cache[n]
        statistik["miss"] += 1
        cache[n] = func(n)
        return cache[n]
    bungkus.cache, bungkus.statistik = cache, statistik
    return bungkus

@memoize_sendiri
def jumlah_cara_memo(n):
    return 1 if n <= 1 else jumlah_cara_memo(n-1) + jumlah_cara_memo(n-2)

for n in range(16):
    assert jumlah_cara_naive(n) == jumlah_cara_memo(n)
assert jumlah_cara_memo(10) == 89
for n in (28, 32):
    panggilan["naive"] = 0
    t0 = time.time(); a = jumlah_cara_naive(n); tn = time.time()-t0
    t0 = time.time(); b = jumlah_cara_memo(n); tm = time.time()-t0
    s = jumlah_cara_memo.statistik
    print(f"n={n} hasil={a} naive {tn:.3f}s/{panggilan['naive']} panggilan | memo {tm:.4f}s hit={s['hit']} miss={s['miss']} cache={len(jumlah_cara_memo.cache)}")
    assert a == b
sebelum = dict(jumlah_cara_memo.statistik)
t0 = time.time(); lagi = jumlah_cara_memo(32); durasi = time.time()-t0
sesudah = jumlah_cara_memo.statistik
print(f"panggilan kedua n=32: {lagi} dalam {durasi:.5f}s, hit +{sesudah['hit']-sebelum['hit']}, miss +{sesudah['miss']-sebelum['miss']}")
assert sesudah["miss"] == sebelum["miss"]  # semua dari cache
print("130-r3 OK decorator memo sendiri; panggilan kedua seketika; harga memori cache")
