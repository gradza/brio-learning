"""Error budget berbasis request: SLO 99,9%, 200.000 request, 170 gagal."""
total, gagal = 200_000, 170
maks_gagal = total * (1 - 0.999)
sisa = maks_gagal - gagal
print(f"maks={maks_gagal:.0f} sisa={sisa:.0f} ({sisa/maks_gagal*100:.0f}% budget tersisa)")
assert abs(maks_gagal-200)<1e-9 and abs(sisa-30)<1e-9
# 8% error di satu region menghabiskan 30 sisa sangat cepat -> prioritaskan reliabilitas.
mitigasi = ["matikan feature flag promosi", "alihkan traffic dari region bermasalah",
            "rollback deploy pembayaran bila dua langkah pertama tidak menurunkan 5xx"]
assert len(mitigasi) == 3
print("139-r3 OK: sisa budget 30 request; mitigasi:", " -> ".join(mitigasi))
