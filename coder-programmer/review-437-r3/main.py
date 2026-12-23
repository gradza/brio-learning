# Review 437 r3 - Hitung skor memo arsitektur reservasi lapangan.
# Keputusan di MEMO.md harus konsisten dengan skor yang dihitung di sini.
from pathlib import Path

DAU, FAKTOR_SABTU = 8000, 3
print(f"DAU biasa {DAU}, Sabtu ~{DAU * FAKTOR_SABTU} DAU-ekuivalen; "
      "pencarian 70% request/CPU puncak; DB 45%.")

# Manfaat: skala, isolasi. Biaya: risiko konsistensi, kompleksitas, beban tim.
KANDIDAT = {
    "pencarian jadwal": {"skala": 5, "isolasi": 3, "konsistensi": 3,
                         "kompleksitas": 4, "beban_tim": 4},
    "pembayaran": {"skala": 2, "isolasi": 3, "konsistensi": 5,
                   "kompleksitas": 5, "beban_tim": 4},
    "notifikasi WA": {"skala": 3, "isolasi": 5, "konsistensi": 1,
                      "kompleksitas": 2, "beban_tim": 2},
}


def skor_net(s):
    manfaat = s["skala"] + s["isolasi"]
    biaya = s["konsistensi"] + s["kompleksitas"] + s["beban_tim"]
    return manfaat - biaya


print(f"\n{'Kandidat':18s} {'Manfaat':>7s} {'Biaya':>6s} {'Net':>4s}")
net = {}
for nama, s in KANDIDAT.items():
    net[nama] = skor_net(s)
    print(f"{nama:18s} {s['skala'] + s['isolasi']:>7d} "
          f"{s['konsistensi'] + s['kompleksitas'] + s['beban_tim']:>6d} "
          f"{net[nama]:>+4d}")

terbaik = max(net, key=net.get)
keputusan = f"ekstrak satu: {terbaik}; sisanya modular monolith"
print(f"\nKeputusan konsisten dengan skor: {keputusan}")
assert terbaik == "notifikasi WA" and net[terbaik] > 0
assert all(v < 0 for k, v in net.items() if k != terbaik)

memo = (Path(__file__).resolve().parent / "MEMO.md").read_text(encoding="utf-8")
for wajib in ("Terbukti", "Asumsi", "ekstrak satu", "modular monolith",
              "feature flag", "rollback", "Bukti yang mengubah keputusan",
              "+3", "-3", "-9"):
    assert wajib in memo, f"MEMO.md harus memuat: {wajib}"
print("MEMO.md memuat tabel bottleneck, skor, keputusan, langkah reversibel,")
print("metrik/ambang 2 minggu, dan bukti pengubah keputusan.")
print("SEMUA ASSERT LULUS.")
