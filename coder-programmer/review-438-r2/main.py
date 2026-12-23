# 438 - Observability checkout: correlationId, log JSON, metrik (review ronde 2)
# Simulasi POST /checkout + mock payment async. 20 request: 15 sukses,
# 3 ditolak (402), 2 timeout (504). Tidak ada token/password/data kartu di log.
import asyncio
import json
from collections import Counter

LOGS = []          # log JSON terstruktur dari kedua sisi
METRIK = {}        # (route, status) -> {"count": n, "durasi_ms": [...]} TANPA userId/requestId
HASIL = []         # ringkasan per request

def catat_log(service, event, correlation_id, route, status, durasi_ms, headers=None):
    entri = {
        "service": service,
        "event": event,
        "correlationId": correlation_id,
        "route": route,
        "status": status,
        "durationMs": durasi_ms,
    }
    if headers is not None:
        entri["headers"] = headers
    LOGS.append(entri)
    print(json.dumps(entri, ensure_ascii=False))
    return entri

async def mock_payment(correlation_id, headers, status, durasi_ms):
    # Mock payment async: menerima correlationId lewat header x-request-id.
    assert headers["x-request-id"] == correlation_id
    await asyncio.sleep(0)  # async tanpa menunggu sungguhan; durasi adalah data simulasi
    event = {200: "payment_completed", 402: "payment_declined", 504: "payment_timeout"}[status]
    catat_log("payment-service", event, correlation_id, "POST /payments",
              status, durasi_ms, headers={"x-request-id": correlation_id})
    return status

async def checkout(i, status, durasi_ms):
    correlation_id = f"req-{i:03d}"
    headers = {"x-request-id": correlation_id}
    catat_log("checkout-api", "checkout_received", correlation_id,
              "POST /checkout", None, 0, headers=headers)
    status_akhir = await mock_payment(correlation_id, headers, status, durasi_ms)
    catat_log("checkout-api", "checkout_completed", correlation_id,
              "POST /checkout", status_akhir, durasi_ms)
    # Metrik per route/status + durasi; label TIDAK memuat userId/requestId/correlationId.
    kunci = ("POST /checkout", status_akhir)
    METRIK.setdefault(kunci, {"count": 0, "durasi_ms": []})
    METRIK[kunci]["count"] += 1
    METRIK[kunci]["durasi_ms"].append(durasi_ms)
    HASIL.append({"correlationId": correlation_id, "status": status_akhir,
                  "durationMs": durasi_ms})

async def main():
    # Rencana deterministik: 15x200, 3x402, 2x504 (timeout paling lambat).
    rencana = ([(200, 120 + 10 * i) for i in range(15)]
               + [(402, 80), (402, 95), (402, 110)]
               + [(504, 3000), (504, 3200)])
    assert len(rencana) == 20
    for i, (status, durasi) in enumerate(rencana, start=1):
        await checkout(i, status, durasi)

asyncio.run(main())

# Ringkasan
total = len(HASIL)
gagal = [h for h in HASIL if h["status"] >= 400]
error_rate = len(gagal) / total
status_gagal_tersering, jumlah_tersering = Counter(h["status"] for h in gagal).most_common(1)[0]
terlambat = max(HASIL, key=lambda h: h["durationMs"])
print(f"\nRingkasan: total={total}, sukses={total - len(gagal)}, gagal={len(gagal)}, "
      f"error rate={error_rate:.0%}")
print(f"Status gagal tersering: {status_gagal_tersering} ({jumlah_tersering}x)")
print(f"Request terlambat: {terlambat['correlationId']} status={terlambat['status']} "
      f"durasi={terlambat['durationMs']} ms")
print("Metrik per route/status:", {str(k): v["count"] for k, v in sorted(METRIK.items())})

# Telusuri satu timeout lewat correlationId di kedua sisi.
timeout_id = next(h["correlationId"] for h in HASIL if h["status"] == 504)
jejak = [log for log in LOGS if log["correlationId"] == timeout_id]
print(f"Jejak timeout {timeout_id}:")
for log in jejak:
    print("  " + json.dumps(log, ensure_ascii=False))

# Assert kecocokan
assert total == 20 and len(gagal) == 5
assert Counter(h["status"] for h in HASIL) == {200: 15, 402: 3, 504: 2}
assert error_rate == 0.25
assert (status_gagal_tersering, jumlah_tersering) == (402, 3)
assert terlambat["status"] == 504 and terlambat["durationMs"] == 3200
assert METRIK[("POST /checkout", 200)]["count"] == 15
assert METRIK[("POST /checkout", 402)]["count"] == 3
assert METRIK[("POST /checkout", 504)]["count"] == 2
# Label metrik bersih dari identifier ber-kardinalitas tinggi.
for route, status in METRIK:
    assert "req-" not in route and "user" not in route.lower()
# Jejak timeout: ada di checkout-api DAN payment-service, header diteruskan.
assert {log["service"] for log in jejak} == {"checkout-api", "payment-service"}
assert any(log.get("headers", {}).get("x-request-id") == timeout_id
           and log["service"] == "payment-service" for log in jejak)
assert len({log["event"] for log in jejak}) == len(jejak)  # event berbeda tiap sisi/langkah
# Tidak ada rahasia di log.
semua_log = json.dumps(LOGS).lower()
for terlarang in ["token", "password", "card", "kartu", "4111", "secret"]:
    assert terlarang not in semua_log, terlarang
print("438 OK: semua assert lulus.")
