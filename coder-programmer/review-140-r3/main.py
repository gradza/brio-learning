"""Rencana hemat >=35% dari Rp4.850.000 tanpa menyentuh VM produksi."""
awal = {"prod": 1_800_000, "staging": 900_000, "dev": 600_000,
        "snapshot": 350_000, "db_test": 1_200_000}
assert sum(awal.values()) == 4_850_000
baru = {
    "prod": 1_800_000,                    # dipertahankan: CPU puncak 82% jam sibuk
    "staging": round(900_000 * 40/168),   # jadwal Sen-Jum 09-17
    "dev": round(600_000 * 40/168),       # jadwal sama, idle 70%
    "snapshot": 0,                        # setelah verifikasi+karantina, baru hapus
    "db_test": 600_000,                   # right-size setengah: puncak CPU 30%, mem 35%
}
hemat = sum(awal.values()) - sum(baru.values())
persen = hemat / sum(awal.values()) * 100
print("baru:", baru, "total", sum(baru.values()), f"hemat Rp{hemat:,} ({persen:.1f}%)")
assert persen >= 35 and baru["prod"] == awal["prod"]
print("140-r3 OK: target 35% tercapai tanpa menurunkan VM produksi")
