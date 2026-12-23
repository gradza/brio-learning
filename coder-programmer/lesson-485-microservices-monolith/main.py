"""485 Microservices vs monolith: skor pemisahan dari metrik terukur."""
# metrik per modul 0..1: kebutuhan skala mandiri, rilis mandiri, batas data jelas
modules = {
    "katalog":     {"skala": 0.6, "rilis": 0.3, "data": 0.9, "tim": 1},
    "pesanan":     {"skala": 0.5, "rilis": 0.4, "data": 0.8, "tim": 1},
    "pembayaran":  {"skala": 0.4, "rilis": 0.2, "data": 0.95, "tim": 1},
    "notifikasi":  {"skala": 0.7, "rilis": 0.5, "data": 0.9, "tim": 1},
}
W = {"skala": 0.35, "rilis": 0.35, "data": 0.30}
def separation_score(m):
    return round(sum(m[k]*W[k] for k in W), 3)
scores = {name: separation_score(m) for name, m in modules.items()}
avg = round(sum(scores.values())/len(scores), 3)
# kondisi pemicu terukur untuk memecah layanan
triggers = {
    "skor_rata_rata>=0.65": avg >= 0.65,
    "tim_mandiri>=3": sum(m["tim"] for m in modules.values()) >= 3 and len(modules) >= 3,
    "deploy_modul>4x/minggu": False,   # saat ini 1x/minggu bersama
    "beban_modul>5x_modul_lain": False,
}
# tim masih 1 orang/1 tim -> pemicu tim sebenarnya belum terpenuhi walau modul 4
triggers["tim_mandiri>=3"] = False
decision = "microservices" if sum(triggers.values()) >= 2 else "monolith modular"
assert scores["notifikasi"] == 0.69 and scores["pembayaran"] == 0.495
assert avg == 0.581 and decision == "monolith modular"
# skenario masa depan: notifikasi meledak -> skor naik melewati ambang
future = dict(modules["notifikasi"], skala=1.0, rilis=0.9)
assert separation_score(future) == 0.935 >= 0.65
print(f"skor pemisahan per modul={scores} rata-rata={avg} (ambang 0.65)")
print(f"pemicu={triggers} -> keputusan: {decision} dulu; kandidat pecah pertama: notifikasi")
print("OK 485 keputusan monolith modular berbasis metrik + pemicu terukur")
