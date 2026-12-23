# 448 Portofolio GitHub (review ronde 2) - audit klaim vs bukti.
# Penjelasan: perekrut memverifikasi dalam ~2 menit; klaim tanpa bukti <=2 klik
# dianggap lemah. Perbaikan: tautan Bukti cepat di atas README, bukan badge/commit.
klaim = [
 ("membangun API andal", {"demo": "tautan contoh request-response", "kode": "handler+error handling",
                          "test": "CI hijau", "keputusan": "idempotency key, trade-off: store eksternal"}, 1),
 ("menguasai React", {"demo": None, "kode": "komponen CRUD", "test": None, "keputusan": None}, 4),
 ("otomasi Python", {"demo": "contoh output CSV", "kode": "skrip ETL", "test": "pytest lulus",
                     "keputusan": "idempoten, trade-off: lebih lambat"}, 2),
]
def nilai(bukti, klik):
    lengkap = all(bukti.values())
    return "kuat" if lengkap and klik <= 2 else "lemah"
for nama, bukti, klik in klaim:
    print(f"{nama:20} klik={klik} bukti={sum(bool(v) for v in bukti.values())}/4 -> {nilai(bukti, klik)}")
lemah = [n for n, b, k in klaim if nilai(b, k) == "lemah"]
assert lemah == ["menguasai React"]
readme_perbaikan = """# Proyek React CRUD
Masalah: daftar produk lambat & sulit dicari -> Solusi: virtualized list + filter
debounce -> Hasil terukur: render 1.000 item tanpa jank (profiling terlampir).
## Bukti cepat
- Demo: <tautan demo> | Test: <tautan CI hijau> | Keputusan: <catatan trade-off>"""
# Uji 90 detik disimulasikan: ketiga bukti kini di bagian atas README (1 klik)
assert "Bukti cepat" in readme_perbaikan and readme_perbaikan.index("Bukti cepat") < 400
print(readme_perbaikan)
print("448 r2 PASS: klaim lemah teridentifikasi, README masalah->solusi->hasil + Bukti cepat")
