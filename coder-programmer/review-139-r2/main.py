"""Error budget SLO 99,9% / 30 hari, downtime terpakai 38 menit."""
total_menit = 30 * 24 * 60
budget = total_menit * (1 - 0.999)
sisa = budget - 38
terpakai_persen = 38 / budget * 100
print(f"total={total_menit} budget={budget:.1f} sisa={sisa:.1f} terpakai={terpakai_persen:.1f}%")
assert total_menit == 43200 and abs(budget - 43.2) < 1e-9
assert abs(sisa - 5.2) < 1e-9 and terpakai_persen > 87
keputusan = "NO-GO rilis promosi berisiko besok" if sisa < 10 else "GO"
assert keputusan.startswith("NO-GO")
print("139-r2 OK:", keputusan, "- sisa budget hanya 5,2 menit")
