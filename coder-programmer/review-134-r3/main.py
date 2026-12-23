"""Kapasitas A/B 20 rps, C 10 rps; normal 40, flash sale 75, target util <=80%."""
import math
kap = {"A": 20, "B": 20, "C": 10}
def tabel(trafik, bobot):
    return {s: trafik * bobot[s] / sum(bobot.values()) / kap[s] * 100 for s in kap}
merata = tabel(40, {"A": 1, "B": 1, "C": 1})
weighted = tabel(40, {"A": 2, "B": 2, "C": 1})
print("normal 40 rps utilisasi % merata  :", {k: round(v) for k, v in merata.items()})
print("normal 40 rps utilisasi % weighted:", {k: round(v) for k, v in weighted.items()})
assert merata["C"] > 100 and all(v <= 100 for v in weighted.values())
# Puncak 75 rps, util maks 80% -> kapasitas total perlu >= 75/0.8 = 93.75
perlu = 75 / 0.8
punya = sum(kap.values())
baru = math.ceil((perlu - punya) / 20)
print(f"puncak 75 rps: kapasitas perlu {perlu:.2f}, punya {punya}, instance baru (20 rps) = {baru}, total {punya + baru*20}")
assert baru == 3 and 75 / (punya + baru * 20) <= 0.8
print("autoscaling: scale out util>70% selama 2 menit (+1, maks 8); scale in util<35% selama 10 menit (-1, min 3); cooldown 5 menit; pre-scale sebelum flash sale terjadwal")
print("keputusan: tambah instance Rp15rb/jam (+20 rps) > upgrade C Rp18rb/jam (+10 rps): lebih murah, kapasitas lebih besar, redundansi lebih baik")
print("134-r3 OK weighted adil, kebutuhan puncak terhitung, aturan autoscaling anti-flapping")
