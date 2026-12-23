# Review 438 r3 - GET /checkout, mock pembayaran async, correlation ID,
# log JSON dua sisi, metrik counter + ringkasan durasi, mode gangguan.
# Durasi disimulasikan (angka ms), bukan sleep nyata 800 ms per request.
import json
from collections import Counter, defaultdict

JUMLAH_REQUEST = 40
log_semua = []
counter = Counter()                 # label: route + status saja
durasi_per_label = defaultdict(list)  # TANPA label userId/requestId


def catat_metrik(route, status, durasi_ms):
    kunci = (route, status)
    counter[kunci] += 1
    durasi_per_label[kunci].append(durasi_ms)


def pembayaran_async(i):
    # Mode gangguan deterministik: 1/5 error 502, 2/5 delay +800 ms.
    if i % 5 == 0:
        return 502, 120          # downstream gagal cepat
    if i % 5 in (1, 2):
        return 200, 60 + 800     # downstream lambat (delay 800 ms)
    return 200, 60 + (i % 4) * 10


hasil = []
for i in range(1, JUMLAH_REQUEST + 1):
    trace_id = f"trace-{i:03d}"   # correlation ID: x-correlation-id
    status, durasi_downstream = pembayaran_async(i)
    overhead_api = 12
    durasi_total = durasi_downstream + overhead_api
    log_semua.append({"service": "checkout-api", "traceId": trace_id,
                      "route": "GET /checkout", "status": status,
                      "durationMs": durasi_total})
    log_semua.append({"service": "payment-service", "traceId": trace_id,
                      "route": "POST /payments", "status": status,
                      "durationMs": durasi_downstream})
    catat_metrik("GET /checkout", status, durasi_total)
    hasil.append({"i": i, "traceId": trace_id, "status": status,
                  "downstream": durasi_downstream, "total": durasi_total})

gagal = [h for h in hasil if h["status"] >= 500]
lambat = [h for h in hasil if h["total"] > 500]
persen_gagal = 100 * len(gagal) / len(hasil)
rata_downstream_lambat = sum(h["downstream"] for h in lambat) / len(lambat)
rata_total_lambat = sum(h["total"] for h in lambat) / len(lambat)
porsi_downstream = rata_downstream_lambat / rata_total_lambat

print(f"Request campuran: {len(hasil)} (mode gangguan delay 800 ms + error 502)")
print(f"Gagal 502: {len(gagal)}/{len(hasil)} = {persen_gagal:.1f}%")
print(f"Lambat (>500 ms): {len(lambat)} request, rata-rata total "
      f"{rata_total_lambat:.0f} ms, downstream {rata_downstream_lambat:.0f} ms "
      f"({porsi_downstream:.1%} dari total) -> sumber lambat: downstream "
      "pembayaran, bukan API checkout (overhead hanya 12 ms).")

print("\nMetrik counter route/status + ringkasan durasi (tanpa userId/requestId):")
for (route, status), jumlah in sorted(counter.items()):
    d = durasi_per_label[(route, status)]
    print(f"  {route} status={status}: count={jumlah} "
          f"avg={sum(d) / len(d):.0f} ms max={max(d)} ms")

contoh = lambat[0]
print(f"\nSatu trace lengkap lambat ({contoh['traceId']}, "
      f"x-correlation-id sama di dua layanan):")
for log in log_semua:
    if log["traceId"] == contoh["traceId"]:
        print(" ", json.dumps(log))

# Assert: correlation ID sama dua sisi untuk setiap request.
for i in range(1, JUMLAH_REQUEST + 1):
    pasangan = [l for l in log_semua if l["traceId"] == f"trace-{i:03d}"]
    assert len(pasangan) == 2
    assert {l["service"] for l in pasangan} == {"checkout-api", "payment-service"}
    assert all(set(l) == {"service", "traceId", "route", "status", "durationMs"}
               for l in pasangan)
# Metrik menunjuk route/status bermasalah; label bebas userId/requestId.
assert counter[("GET /checkout", 502)] == len(gagal) == 8
assert all("userId" not in str(k) and "requestId" not in str(k) for k in counter)
# Angka mendukung kesimpulan: downstream mendominasi kelambatan.
assert persen_gagal == 20.0 and porsi_downstream > 0.9
print("\nKesimpulan didukung angka: 20,0% gagal 502 dari downstream dan "
      f"{porsi_downstream:.1%} durasi lambat berasal dari downstream.")
print("SEMUA ASSERT LULUS.")
