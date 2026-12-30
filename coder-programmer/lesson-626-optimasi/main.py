import time, random
random.seed(7); data=[random.randrange(5000) for _ in range(10000)]
def dup_nested(d):
    out=set()
    for i in range(len(d)):
        for j in range(i+1,len(d)):
            if d[i]==d[j]: out.add(d[i])
    return out
def dup_set(d):
    seen=set(); out=set()
    for v in d:
        (out if v in seen else seen).add(v)
    return out
t0=time.perf_counter(); a=dup_set(data); t_set=time.perf_counter()-t0
kecil=data[:2000]
t0=time.perf_counter(); b=dup_nested(kecil); t_nested=time.perf_counter()-t0
assert a==dup_set(data) and b==dup_set(kecil)
print(f"PASS 626 set 10k={t_set*1000:.1f}ms nested 2k={t_nested*1000:.1f}ms duplikat={len(a)}")
