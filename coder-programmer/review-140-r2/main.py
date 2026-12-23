"""Jadwal hemat cloud: jam operasi/minggu sebelum vs sesudah."""
# Produksi: penuh Sen-Jum 08-18 (10j), scale-down 0,5x di luar itu; tidak pernah mati total.
prod_sebelum = 24 * 7
prod_sesudah_ekuivalen = 5 * 10 * 1.0 + (24 * 7 - 5 * 10) * 0.5
# Dev: hanya Sen-Jum 09-17 (8j), mati di luar itu.
dev_sebelum, dev_sesudah = 24 * 7, 5 * 8
for nama, s, a in [("prod", prod_sebelum, prod_sesudah_ekuivalen), ("dev", dev_sebelum, dev_sesudah)]:
    print(nama, s, "->", a, f"hemat {(1-a/s)*100:.1f}%")
assert prod_sesudah_ekuivalen == 109 and dev_sesudah == 40
assert round((1 - dev_sesudah / dev_sebelum) * 100, 1) == 76.2
indikator = {"cpu_p95": "<80%", "memori": "<85%", "error_rate": "<1%", "latency_p95": "naik <20%"}
assert len(indikator) >= 3
print("140-r2 OK: prod 168->109 ekuivalen jam, dev 168->40 jam")
