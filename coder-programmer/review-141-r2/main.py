"""Validasi input, log JSON, analisis drift normal vs bergeser (30 request)."""
import json, statistics, time
def prediksi(fitur):  # model v1 dummy deterministik, bukan latih ulang
    if not isinstance(fitur, (int, float)) or not (0 <= fitur <= 100):
        return 422, None
    return 200, 1 if fitur >= 50 else 0

log = []
def kirim(fitur, kelompok):
    t0 = time.perf_counter(); kode, pred = prediksi(fitur)
    log.append({"timestamp": "2026-12-18T06:00:00+07:00", "model_version": "v1",
                "input": fitur, "prediction": pred, "status": kode, "kelompok": kelompok,
                "latency_ms": round((time.perf_counter() - t0) * 1000, 3)})
    return kode

for i in range(20): kirim(30 + i * 2, "normal")        # 30..68 mirip latih
for i in range(7): kirim(85 + i * 2, "bergeser")       # jauh di atas normal
for buruk in [-5, 150, "teks"]: assert kirim(buruk, "bergeser") == 422
assert len(log) == 30 and sum(1 for r in log if r["status"] == 422) == 3
assert all(json.dumps(r) for r in log)
def ringkas(k):
    rows = [r for r in log if r["kelompok"] == k and r["status"] == 200]
    return {"n": len(rows), "rata_fitur": statistics.mean(r["input"] for r in rows),
            "pct_positif": 100 * statistics.mean(r["prediction"] for r in rows),
            "error_rate": 100 * sum(1 for r in log if r["kelompok"] == k and r["status"] != 200)
                          / max(1, sum(1 for r in log if r["kelompok"] == k))}
n, b = ringkas("normal"), ringkas("bergeser")
print("normal", n); print("bergeser", b)
geser_persen = (b["rata_fitur"] - n["rata_fitur"]) / n["rata_fitur"] * 100
alert = geser_persen > 20 or abs(b["pct_positif"] - n["pct_positif"]) > 15
assert alert and b["pct_positif"] == 100
print(f"141-r2 OK: 30 req, 3x422, fitur bergeser {geser_persen:.0f}%, alert={alert}")
