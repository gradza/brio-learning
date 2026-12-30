"""Review 514 r2: Optimasi Algoritma — top-k dari 300.000 skor.

Hipotesis sebelum ukur:
- k=10: heap jauh lebih cepat dari sort penuh (O(n log k) ~ O(n) kecil vs O(n log n)),
  memori tambahan O(k) vs O(n) untuk salinan terurut.
- k=1000: heap masih unggul, selisih menyempit.
- k=100000 (= n/3): keunggulan heap hilang/balik — log k besar, heap Python-level
  (loop manual) kalah dari sort C yang sangat teroptimasi; nlargest juga mendekati sort.
"""
import heapq
import random
import statistics
import time

N = 300_000
SEED = 20261227
KS = (10, 1_000, 100_000)


def sort_penuh(data, k):
    return sorted(data, reverse=True)[:k]


def nlargest(data, k):
    return heapq.nlargest(k, data)


def min_heap_manual(data, k):
    heap = []
    for x in data:
        if len(heap) < k:
            heapq.heappush(heap, x)
        elif x > heap[0]:
            heapq.heapreplace(heap, x)
    return sorted(heap, reverse=True)


VERSI = [("sort-penuh", sort_penuh), ("heapq.nlargest", nlargest), ("min-heap-manual", min_heap_manual)]


def median_waktu(fn, data, k, ulang=3):
    waktu = []
    hasil = None
    for _ in range(ulang):
        t0 = time.perf_counter()
        hasil = fn(data, k)
        waktu.append(time.perf_counter() - t0)
    return statistics.median(waktu), hasil


def main():
    rng = random.Random(SEED)
    data = [rng.random() * 1000 for _ in range(N)]
    print(f"n={N} seed={SEED} median dari 3x perf_counter")
    print(f"{'k':>8} | {'versi':<16} | {'median (ms)':>11} | kompleksitas waktu | memori tambahan")
    for k in KS:
        acuan = None
        for nama, fn in VERSI:
            med, hasil = median_waktu(fn, data, k)
            if acuan is None:
                acuan = hasil
            assert hasil == acuan, f"hasil {nama} k={k} beda dari sort penuh"
            assert len(hasil) == k and hasil == sorted(hasil, reverse=True)
            if nama == "sort-penuh":
                komp, mem = "O(n log n)", "O(n) salinan terurut"
            else:
                komp, mem = "O(n log k)", f"O(k) = {k} elemen"
            print(f"{k:>8} | {nama:<16} | {med*1000:>11.2f} | {komp:<18} | {mem}")
    print("PASS 514: ketiga versi hasil identik persis untuk k=10/1000/100000")


if __name__ == "__main__":
    main()
