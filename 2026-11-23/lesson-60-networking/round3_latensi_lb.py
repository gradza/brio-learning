import time, sys, itertools, statistics
sys.path.insert(0, 'lesson-60-networking')
from proxy_tls import connect_tls
def latensi(host, n=3):
    out = []
    for _ in range(n):
        t = time.perf_counter()
        s = connect_tls(host); s.close()
        out.append((time.perf_counter() - t) * 1000)
    return out
lat = latensi('example.com')
print(f'L60R3 handshake TLS (via CONNECT) example.com: {[f"{x:.0f}ms" for x in lat]} rata-rata {statistics.mean(lat):.0f}ms')
lb = itertools.cycle(['srv-1', 'srv-2', 'srv-3'])
dist = [next(lb) for _ in range(9)]
assert dist.count('srv-1') == 3 and dist.count('srv-2') == 3 and dist.count('srv-3') == 3
print('L60R3 round-robin 9 request:', dist, '-> merata 3/3/3')
print('L60R3 PASS')
