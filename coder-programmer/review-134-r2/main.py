"""Flash sale 900 rps: round robin merata vs weighted 2:2:1 + failover."""
kapasitas = {"A": 400, "B": 400, "C": 200}
trafik = 900
print("round robin merata:")
for s, cap in kapasitas.items():
    beban = trafik / 3
    print(f"  {s}: {beban:.0f} rps / kapasitas {cap} = {beban/cap*100:.0f}% {'OVERLOAD' if beban > cap else ''}")
assert trafik/3 > kapasitas["C"]  # C overload walau total 1000 > 900
bobot = {"A": 2, "B": 2, "C": 1}
print("weighted round robin 2:2:1:")
for s, cap in kapasitas.items():
    beban = trafik * bobot[s] / sum(bobot.values())
    print(f"  {s}: {beban:.0f} rps / {cap} = {beban/cap*100:.0f}%")
    assert beban <= cap
sisa = kapasitas["B"] + kapasitas["C"]
print(f"A mati: kapasitas sisa {sisa} rps, kurang {trafik-sisa} rps dari {trafik}")
assert sisa == 600 and trafik - sisa == 300
print("rencana: tambah server seukuran A (scale out), rate-limit/antre non-kritis, prioritaskan checkout; session di Redis (stateless)")
print("134-r2 OK merata != adil bila kapasitas beda; weighted proporsional; failover terhitung")
