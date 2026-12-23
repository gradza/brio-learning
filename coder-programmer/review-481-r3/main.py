
"""481 r3: gabung tali biaya minimum dengan heap O(n log n)."""
import heapq
def biaya_minimum_gabung_tali(panjang):
    heap = list(panjang)          # salinan: masukan tidak diubah
    heapq.heapify(heap)
    total = 0
    while len(heap) > 1:
        a = heapq.heappop(heap); b = heapq.heappop(heap)
        total += a + b
        heapq.heappush(heap, a + b)
    return total

kasus = [([4,3,2,6],29),([1,1,1,1],8),([],0),([5],0),([1,2,3],9)]
for masuk, harap in kasus:
    salinan = list(masuk); hasil = biaya_minimum_gabung_tali(masuk)
    assert hasil == harap and masuk == salinan, (masuk, hasil)
    print(masuk, "->", hasil)
# Penjelasan: dua tali terpendek yang digabung lebih dulu menghasilkan tali
# baru yang ikut dihitung paling sedikit kali pada penggabungan berikutnya,
# karena setiap penggabungan sesudahnya menambahkan panjangnya lagi ke biaya.
# Menunda tali panjang berarti panjangnya baru masuk biaya di tahap akhir.
# Jadi pilihan lokal dua-terpendek aman dan optimal (pola Huffman).
# Terpanjang dulu pada [4,3,2,6]: 6+4=10, 10+3=13, 13+2=15 -> total 38 > 29.
terpanjang = (6+4) + (10+3) + (13+2)
print(f"terpanjang dulu: 10+13+15={terpanjang} > optimal 29")
assert terpanjang == 38
print("481 r3 OK")
