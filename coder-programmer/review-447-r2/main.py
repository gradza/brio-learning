# 447 Pola Wawancara Coding (review ronde 2) - klasifikasi dulu, baru kode.
# A) dua elemen berjumlah target, tak terurut, O(n) -> hash map komplemen.
#    Invariant: map berisi nilai yang sudah dilihat; komplemen ditemukan = pasangan ada.
# B) hapus duplikat in-place array terurut -> two pointer (slow/fast).
#    Invariant: arr[:slow] unik dan terurut.
# C) subarray terpanjang jumlah<=K, non-negatif -> sliding window.
#    Invariant: jumlah jendela selalu <=K setelah menyusut dari kiri (monoton krn non-negatif).
def ada_pasangan(arr, target):  # O(n) waktu, O(n) ruang
    terlihat = set()
    for x in arr:
        if target - x in terlihat: return True
        terlihat.add(x)
    return False
def hapus_duplikat(arr):  # O(n) waktu, O(1) ruang ekstra
    if not arr: return 0
    slow = 1
    for fast in range(1, len(arr)):
        if arr[fast] != arr[slow - 1]:
            arr[slow] = arr[fast]; slow += 1
    return slow
def terpanjang_maks_k(arr, k):  # O(n) waktu, O(1) ruang
    kiri = jumlah = terbaik = 0
    for kanan, x in enumerate(arr):
        jumlah += x
        while jumlah > k and kiri <= kanan:
            jumlah -= arr[kiri]; kiri += 1
        terbaik = max(terbaik, kanan - kiri + 1 if jumlah <= k else 0)
    return terbaik
assert ada_pasangan([3, 2, 4], 6) and ada_pasangan([3, 3], 6) and not ada_pasangan([3], 6)
a = [0, 0, 1, 1, 2]; k = hapus_duplikat(a); assert k == 3 and a[:k] == [0, 1, 2]
assert hapus_duplikat([]) == 0
assert terpanjang_maks_k([1, 2, 1, 0, 1], 3) == 3
assert terpanjang_maks_k([1, 2, 3], 0) == 0
print("A hash map, B two pointer, C sliding window: semua kasus wajib lulus")
print("447 r2 PASS")
