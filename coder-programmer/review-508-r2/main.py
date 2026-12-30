"""Insiden biaya cloud: rencana hemat tanpa mengorbankan keandalan (stdlib).

Budget USD 1.000/bulan, hari ke-18 alert 80% terpicu.
Penghematan jadwal dihitung dari jam pakai nyata vs 168 jam/minggu.
"""

RESOURCES = [
    # nama, biaya/bln, cpu_rata2, cpu_puncak, jam_pakai_per_minggu, tag lengkap?
    ("vm-checkout-prod", 400, 15, 92, 168, True),
    ("vm-dev", 180, 3, 10, 40, False),
    ("db-staging", 220, 20, 55, 40, True),
    ("snapshot-2tb", 160, 0, 0, 0, False),
    ("load-balancer", 90, 0, 0, 0, True),
]
REQUIRED_TAGS = ("owner", "environment", "cost-center", "expiry")


def schedule_saving(monthly_cost, used_hours_per_week):
    """Hemat bila resource hanya menyala jam pakai (asumsi tagihan per jam)."""
    return round(monthly_cost * (168 - used_hours_per_week) / 168, 2)


def plan():
    actions = []
    # 24 jam: yang jelas idle/tanpa backend, risiko keandalan nol-rendah.
    actions.append(("24 jam", "Hapus load balancer tanpa backend aktif", 90.0, "nol"))
    actions.append(("24 jam", "Snapshot 2TB tak terpakai 180 hari: verifikasi bukan "
                    "satu-satunya backup, lalu hapus/arsipkan tier murah", 160.0, "rendah bila terverifikasi"))
    actions.append(("24 jam", "Jadwalkan vm-dev hanya jam kerja + beri tag owner/env",
                    schedule_saving(180, 40), "rendah"))
    # 1 minggu
    actions.append(("1 minggu", "Jadwalkan db-staging Senin-Jumat 09.00-17.00",
                    schedule_saving(220, 40), "rendah"))
    actions.append(("1 minggu", "Uji autoscaling/right-size checkout di staging "
                    "dengan beban puncak flash sale; JANGAN perkecil langsung", 0.0,
                    "sedang, karena itu diuji dulu"))
    # Jangka panjang: tagging wajib + alert bertingkat (kebijakan di catatan).
    actions.append(("jangka panjang", "Tagging wajib + penegakan policy + alert 50/80/100%",
                    0.0, "menurunkan risiko"))
    return actions


def validate_tags(tags: dict, temporary: bool) -> list:
    missing = [t for t in REQUIRED_TAGS if temporary or t != "expiry"]
    return [t for t in missing if not tags.get(t)]


def alert_level(spent_pct: float) -> str:
    if spent_pct >= 100:
        return "100%: eskalasi manajer + freeze resource baru non-esensial"
    if spent_pct >= 80:
        return "80%: on-call + owner, rencana aksi 24 jam"
    if spent_pct >= 50:
        return "50%: owner & cost-center, tinjau tren"
    return "normal"


def right_size_safe(cpu_avg, cpu_peak) -> bool:
    # Rata-rata rendah tidak cukup: puncak menentukan kapasitas yang dibutuhkan.
    return cpu_peak < 70


def main() -> None:
    actions = plan()
    total = sum(a[2] for a in actions)
    assert schedule_saving(180, 40) == 137.14
    assert schedule_saving(220, 40) == 167.62
    assert total == 90 + 160 + 137.14 + 167.62  # 554,76/bln tanpa menyentuh checkout
    assert not right_size_safe(15, 92), "checkout puncak 92% tidak aman diperkecil"
    assert right_size_safe(10, 55)
    assert validate_tags({"owner": "tim-a"}, temporary=True) == ["environment", "cost-center", "expiry"]
    assert validate_tags({"owner": "a", "environment": "prod", "cost-center": "cc1"},
                         temporary=False) == []
    assert alert_level(80).startswith("80%") and alert_level(100).startswith("100%")
    # Hari ke-18 sudah 80% -> proyeksi akhir bulan jauh di atas budget.
    projected = 800 / 18 * 30
    assert projected > 1000
    for horizon, name, saving, risk in actions:
        print(f"[{horizon}] {name} | hemat USD {saving:.2f}/bln | risiko: {risk}")
    print(f"total hemat teridentifikasi USD {total:.2f}/bln; proyeksi tanpa aksi USD {projected:.0f}/bln")
    print("OK 508-r2: hitungan hemat, tagging, alert, guard puncak — assert lulus")


if __name__ == "__main__":
    main()
