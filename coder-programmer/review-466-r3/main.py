"""466 r3: bottleneck tersembunyi 20rb transaksi, 300 pertanyaan, nlargest."""
import random, time, cProfile, pstats, io, heapq
random.seed(42)
transaksi = [(random.randint(0, 999), random.randint(1, 5)) for _ in range(20000)]
pertanyaan = [random.randint(0, 999) for _ in range(300)]
def versi_lambat():
    return {q: sum(j for pid, j in transaksi if pid == q) for q in pertanyaan}
def versi_cepat():
    agg = {}
    for pid, j in transaksi:
        agg[pid] = agg.get(pid, 0) + j
    jawab = {q: agg.get(q, 0) for q in pertanyaan}
    top10 = heapq.nlargest(10, agg.items(), key=lambda kv: kv[1])
    return jawab, top10
pr = cProfile.Profile(); pr.enable(); lambat = versi_lambat(); pr.disable()
s = io.StringIO(); pstats.Stats(pr, stream=s).sort_stats("tottime").print_stats(3)
print("\n".join(s.getvalue().splitlines()[4:9]))
print("Prediksi bottleneck: pemindaian ulang O(pertanyaan x transaksi).")
t0 = time.perf_counter(); versi_lambat(); t_lambat = time.perf_counter() - t0
t0 = time.perf_counter(); cepat, top10 = versi_cepat(); t_cepat = time.perf_counter() - t0
assert lambat == cepat and len(top10) == 10
assert top10 == sorted(top10, key=lambda kv: -kv[1])
print(f"lambat={t_lambat:.4f}s O(q*n) memori O(q) | cepat={t_cepat:.4f}s O(n+q+k log 10) memori O(produk unik)")
print("top10:", top10[:3], "...")
assert t_cepat < t_lambat
print("Kesimpulan: profiling menunjuk pemindaian berulang; dict 1x agregasi +")
print("nlargest tanpa sort penuh. Versi lambat cukup bila data/pertanyaan kecil sekali pakai.")
print("466 r3 OK")
