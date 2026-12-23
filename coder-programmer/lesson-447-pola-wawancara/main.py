"""Substring terpanjang tanpa karakter berulang: brute force vs sliding window."""

def brute(s):
    terbaik = ""
    for i in range(len(s)):
        for j in range(i + 1, len(s) + 1):
            sub = s[i:j]
            if len(set(sub)) == len(sub) and len(sub) > len(terbaik):
                terbaik = sub
    return terbaik

def sliding(s):
    # Invariant: jendela s[kiri:kanan+1] selalu tanpa karakter berulang.
    terakhir, kiri, terbaik = {}, 0, ""
    for kanan, c in enumerate(s):
        if c in terakhir and terakhir[c] >= kiri:
            kiri = terakhir[c] + 1
        terakhir[c] = kanan
        if kanan - kiri + 1 > len(terbaik):
            terbaik = s[kiri:kanan + 1]
    return terbaik

def dua_pointer(arr, target):  # arr terurut, memori tambahan O(1)
    i, j = 0, len(arr) - 1
    while i < j:
        jumlah = arr[i] + arr[j]
        if jumlah == target: return (arr[i], arr[j])
        if jumlah < target: i += 1
        else: j -= 1
    return None

for s in ["abcabcbb", "bbbbb", "pwwkew", "", "abcdef"]:
    b, w = brute(s), sliding(s)
    print(f"{s!r:12s} brute {b!r} sliding {w!r}")
    assert len(b) == len(w) and len(set(w)) == len(w)
assert len(sliding("abcabcbb")) == 3 and len(sliding("pwwkew")) == 3
assert dua_pointer([1, 2, 4, 7, 11], 13) == (2, 11)
print("kompleksitas: brute O(n^3) -> sliding window O(n), ruang O(min(n, alfabet))")
print("447 OK sliding window = brute pada semua kasus; two pointers O(n)/O(1)")
