"""495 r2: user >K request dalam jendela W detik.
Klarifikasi: log diasumsikan terurut naik per user (diurutkan bila tidak),
timestamp sama dihitung, batas W inklusif [t-W, t], kembalikan himpunan
userId yang pernah melebihi K. Brute O(n^2)/O(1); sliding window
O(n)/O(n) terburuk; stream memori terbatas: deque per user dibuang
di luar jendela, pengorbanan: user sangat banyak tetap menyimpan state.
"""
from collections import defaultdict, deque

def brute(log, K, W):
    hasil = set()
    for uid, t in log:
        if sum(1 for u2, t2 in log if u2 == uid and t - W <= t2 <= t) > K:
            hasil.add(uid)
    return hasil

def sliding(log, K, W):
    per = defaultdict(deque); hasil = set()
    for uid, t in sorted(log, key=lambda x: x[1]):
        dq = per[uid]
        while dq and dq[0] < t - W:
            dq.popleft()
        dq.append(t)
        if len(dq) > K:
            hasil.add(uid)
    return hasil

def stream(log_iter, K, W, maks_user=1000):
    """Stream: hanya simpan timestamp dalam jendela; bila user melebihi
    batas, user terlama dibuang (trade-off: bisa melewatkan pelanggaran
    user yang dibuang — dinyatakan, bukan disembunyikan)."""
    per = {}; hasil = set(); dibuang = 0
    for uid, t in log_iter:
        if uid not in per:
            if len(per) >= maks_user:
                per.pop(next(iter(per))); dibuang += 1
            per[uid] = deque()
        dq = per[uid]
        while dq and dq[0] < t - W:
            dq.popleft()
        dq.append(t)
        if len(dq) > K:
            hasil.add(uid)
    return hasil, dibuang

kasus = [
    ([], 2, 10, set()),                                   # kosong
    ([("a", 1)], 0, 10, {"a"}),                           # K=0
    ([("a", 0), ("a", 10), ("a", 20)], 1, 10, {"a"}),     # tepat batas W
    ([("a", 5), ("a", 5), ("a", 5)], 2, 10, {"a"}),       # timestamp sama
    ([("a", i) for i in range(50)] + [("b", 1)], 3, 10, {"a"}),  # dominasi
    ([("a", 0), ("a", 100)], 1, 10, set()),               # di luar jendela
]
for log, K, W, harap in kasus:
    assert brute(log, K, W) == harap, (log, K, W)
    assert sliding(log, K, W) == harap
    s, _ = stream(iter(sorted(log, key=lambda x: x[1])), K, W)
    assert s == harap
    print(f"K={K} W={W} n={len(log)} -> {sorted(harap)}")
print("Ringkas 60 detik: sliding window per user O(n) waktu, memori "
      "sebesar request dalam jendela; stream membuang yang kedaluwarsa "
      "dan, bila user tak terbatas, mengorbankan user terlama.")
print("495 r2 OK")
