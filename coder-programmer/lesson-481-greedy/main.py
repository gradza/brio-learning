"""481 Greedy: interval scheduling + counterexample koin."""
import itertools, random

def max_activities(acts):
    # sort by finish (tie: start) -- pilihan greedy yang terbukti optimal
    chosen, last_finish = [], float("-inf")
    for s, f in sorted(acts, key=lambda x: (x[1], x[0])):
        if s >= last_finish:
            chosen.append((s, f)); last_finish = f
    return chosen

def brute(acts):
    best = 0
    for r in range(len(acts) + 1):
        for combo in itertools.combinations(acts, r):
            c = sorted(combo)
            if all(c[i][1] <= c[i+1][0] for i in range(len(c)-1)):
                best = max(best, r)
    return best

def greedy_coins(coins, amount):
    out, rem = [], amount
    for c in sorted(coins, reverse=True):
        while rem >= c: out.append(c); rem -= c
    return out if rem == 0 else None

def dp_coins(coins, amount):
    INF = 10**9; dp = [0] + [INF]*amount; pick = [None]*(amount+1)
    for a in range(1, amount+1):
        for c in coins:
            if c <= a and dp[a-c]+1 < dp[a]: dp[a] = dp[a-c]+1; pick[a] = c
    if dp[amount] >= INF: return None
    out, a = [], amount
    while a: out.append(pick[a]); a -= pick[a]
    return sorted(out, reverse=True)

# kasus dasar: tumpang tindih, kosong, selesai sama
assert max_activities([]) == []
assert max_activities([(1,3),(2,4),(3,5)]) == [(1,3),(3,5)]  # sentuh di 3 boleh
assert max_activities([(0,2),(0,2),(2,2)]) == [(0,2),(2,2)]  # selesai sama
acts = [(1,4),(3,5),(0,6),(5,7),(3,9),(5,9),(6,10),(8,11),(8,12),(2,14),(12,16)]
assert len(max_activities(acts)) == 4 == brute(acts)
# bukti vs brute force: 300 kasus acak kecil, seed tetap
rng = random.Random(481); trials = 300
for _ in range(trials):
    n = rng.randint(0, 9)
    case = []
    for _ in range(n):
        s = rng.randint(0, 12); case.append((s, s + rng.randint(0, 5)))
    assert len(max_activities(case)) == brute(case), case
# greedy TIDAK selalu optimal: koin [1,3,4], jumlah 6
g, d = greedy_coins([1,3,4], 6), dp_coins([1,3,4], 6)
assert g == [4,1,1] and d == [3,3] and len(g) > len(d)
assert greedy_coins([1,5,10,25], 41) == dp_coins([1,5,10,25], 41)  # kanonik: cocok
print(f"interval contoh={max_activities(acts)} n=4; brute-force cocok {trials}/{trials} kasus acak")
print(f"koin [1,3,4] jumlah 6: greedy={g} ({len(g)} koin) vs DP optimal={d} ({len(d)} koin) -> greedy gagal")
print("OK 481 greedy interval terbukti vs brute force; counterexample koin ditunjukkan")
