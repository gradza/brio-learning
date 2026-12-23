# 447 Pola Wawancara (review ronde 3) - jebakan pola: subarray terpanjang jumlah tepat K.
# Penjelasan: bilangan negatif membuat jumlah jendela tak monoton -> sliding window
# klasik tak aman. Contoh [3,-2,1] K=2: jendela [3] jumlah 3>K, menyusut membuang 3,
# padahal [3,-2,1] berjumlah 2 adalah jawaban. Solusi: hash map prefix sum indeks
# PALING AWAL, diawali {0:-1}; invariant: map berisi kemunculan pertama tiap prefix
# yang sudah terlihat, jadi prefix-K memberi subarray terpanjang berakhir di i.
def terpanjang_tepat_k(arr, k):  # O(n) waktu, O(n) ruang
    pertama = {0: -1}; prefix = 0; terbaik = 0
    for i, x in enumerate(arr):
        prefix += x
        if prefix - k in pertama: terbaik = max(terbaik, i - pertama[prefix - k])
        if prefix not in pertama: pertama[prefix] = i  # jangan timpa: indeks awal = terpanjang
    return terbaik
kasus = [([3, -2, 1], 2, 3), ([], 0, 0), ([0, 0, 0], 0, 3),
         ([1, -1, 1, -1], 0, 4), ([-2, -1], -3, 2), ([5], 3, 0)]
for arr, k, harap in kasus:
    hasil = terpanjang_tepat_k(arr, k)
    print(f"{arr} K={k} -> {hasil} (harap {harap})"); assert hasil == harap
print("Bila semua positif: jumlah monoton, sliding window O(1) ruang aman.")
print("447 r3 PASS")
