def greedy(n, koin=(4, 3, 1)):
    hasil = []
    for k in koin:
        while n >= k: hasil.append(k); n -= k
    return hasil
def optimal(n, koin=(1, 3, 4)):
    dp = [0] + [99] * n
    for i in range(1, n + 1):
        dp[i] = 1 + min(dp[i - k] for k in koin if k <= i)
    return dp[n]
tidak_optimal = []
for n in range(1, 13):
    g, o = len(greedy(n)), optimal(n)
    print(n, greedy(n), "greedy", g, "optimal", o, "" if g == o else "<- TIDAK OPTIMAL")
    if g != o: tidak_optimal.append(n)
assert tidak_optimal == [6, 10]  # 6: 4+1+1 vs 3+3; 10: 4+4+1+1 vs 4+3+3
# activity selection: sort by finish
akt = [(1, 4), (3, 5), (0, 6), (5, 7), (8, 9), (5, 9)]
pilih, selesai = [], -1
for m, s in sorted(akt, key=lambda x: x[1]):
    if m >= selesai: pilih.append((m, s)); selesai = s
assert pilih == [(1, 4), (5, 7), (8, 9)]
print("609 PASS tidak optimal:", tidak_optimal, "aktivitas:", pilih)
