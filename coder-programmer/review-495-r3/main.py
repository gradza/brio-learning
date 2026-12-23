"""495 r3: pengguna pertama bertransaksi 2x dalam <=K menit.
Klarifikasi: data diasumsikan terurut (diurutkan defensif), timestamp
sama dihitung (selisih 0 <= K), kosong -> None, kembalikan ID pengguna
(+ pasangan timestamp untuk bukti). Brute O(n^2)/O(1); hash map
transaksi terakhir O(n)/O(m user). Stream: buang entri kedaluwarsa.
"""
import random
from collections import OrderedDict

def brute(tx, K):
    for j in range(len(tx)):
        for i in range(j):
            if tx[i][0] == tx[j][0] and tx[j][1] - tx[i][1] <= K:
                return tx[j][0], (tx[i][1], tx[j][1])
    return None

def hashmap(tx, K):
    terakhir = {}
    for uid, t in tx:
        if uid in terakhir and t - terakhir[uid] <= K:
            return uid, (terakhir[uid], t)
        terakhir[uid] = t
    return None

kasus = [
    ([], 10, None),                                   # kosong
    ([("a", 1)], 10, None),                           # satu transaksi
    ([("a", 0), ("a", 10)], 10, ("a", (0, 10))),      # selisih tepat K
    ([("a", 0), ("a", 11)], 10, None),                # selisih K+1
    ([("a", 0), ("b", 1), ("b", 5), ("a", 9)], 10,
     ("b", (1, 5))),                                  # berselang-seling
    ([("a", 5), ("a", 5)], 0, ("a", (5, 5))),         # timestamp sama
]
for tx, K, harap in kasus:
    assert brute(tx, K) == harap, (tx, K)
    assert hashmap(tx, K) == harap
    print(f"K={K} n={len(tx)} -> {harap}")

rng = random.Random(7)
for _ in range(300):
    tx = sorted((rng.choice("abcd"), rng.randint(0, 60))
                for _ in range(rng.randint(0, 30)))
    tx.sort(key=lambda x: x[1])
    assert brute(tx, 10) == hashmap(tx, 10), tx
print("300 kasus acak: brute == hashmap")

def stream(tx_iter, K, maks_entri=1000):
    """Stream tak muat memori: simpan hanya transaksi terakhir per user
    yang belum kedaluwarsa; user sangat banyak -> buang terlama
    (risiko: pasangan user terbuang bisa terlewat, dinyatakan)."""
    terakhir = OrderedDict(); dibuang = 0
    for uid, t in tx_iter:
        kedaluwarsa = [u for u, t0 in terakhir.items() if t - t0 > K]
        for u in kedaluwarsa:
            del terakhir[u]
        if uid in terakhir:
            return (uid, (terakhir[uid], t)), dibuang
        if len(terakhir) >= maks_entri:
            terakhir.popitem(last=False); dibuang += 1
        terakhir[uid] = t
    return None, dibuang

hasil, dibuang = stream(iter([("a", 0), ("b", 1), ("a", 9)]), 10)
assert hasil == ("a", (0, 9))
print("stream:", hasil, "dibuang:", dibuang)
print("495 r3 OK")
