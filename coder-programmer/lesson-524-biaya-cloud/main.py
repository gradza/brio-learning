"""Biaya cloud: inventaris simulasi, 3 kandidat hemat, tag + budget alert.

Angka simulasi (bukan tagihan nyata): biaya/bulan dan pemakaian tiap sumber
daya, penghematan tiap kandidat beserta risiko keandalannya, pemeriksaan
tag wajib, dan ambang budget alert 80%/100%.
"""
import sys

RESOURCES = [
    # nama, biaya $/bln, pemakaian %, tag
    {"name": "compute-api (4 vCPU)", "cost": 146.00, "usage_pct": 22,
     "tags": {"owner": "backend", "env": "prod", "cost-center": "cc-101"}},
    {"name": "database utama", "cost": 180.00, "usage_pct": 65,
     "tags": {"owner": "backend", "env": "prod", "cost-center": "cc-101"}},
    {"name": "object storage 2 TB", "cost": 46.00, "usage_pct": 100,
     "tags": {"owner": "platform", "env": "prod", "cost-center": "cc-102"}},
    {"name": "load balancer", "cost": 25.00, "usage_pct": 40,
     "tags": {"owner": "platform", "env": "prod", "cost-center": "cc-102"}},
    {"name": "log storage (retensi 90 hari)", "cost": 38.00, "usage_pct": 100,
     "tags": {"owner": "platform", "env": "prod"}},  # cost-center hilang!
]

CANDIDATES = [
    # nama, hemat $/bln, risiko keandalan
    ("Rightsize compute-api 4->2 vCPU (pemakaian puncak 22%)",
     146.00 * 0.40,
     "SEDANG: headroom puncak menipis; mitigasi autoscale + alarm CPU 70%"),
    ("Lifecycle: 40% object storage dingin ke kelas arsip (-75%)",
     46.00 * 0.40 * 0.75,
     "RENDAH: ambil arsip lebih lambat (menit-jam); cocok data >90 hari"),
    ("Retensi log 90->30 hari",
     38.00 * (2 / 3),
     "SEDANG: jejak audit/insiden lama hilang; ekspor ringkasan ke arsip dulu"),
]

REQUIRED_TAGS = {"owner", "env", "cost-center"}
MONTHLY_BUDGET = 400.00


def main() -> int:
    total = sum(r["cost"] for r in RESOURCES)
    print(f"{'sumber daya':<36} {'$/bln':>8} {'pakai':>6}")
    for r in RESOURCES:
        print(f"{r['name']:<36} {r['cost']:>8.2f} {r['usage_pct']:>5}%")
    assert abs(total - 435.00) < 1e-9
    print(f"{'TOTAL':<36} {total:>8.2f}")

    savings = 0.0
    print("\nkandidat hemat:")
    for name, save, risk in CANDIDATES:
        savings += save
        print(f"- {name}: hemat ${save:.2f}/bln | risiko {risk}")
    assert len(CANDIDATES) == 3
    # 58,40 + 13,80 + 25,33 = 97,53/bln
    assert abs(savings - 97.5333) < 0.01, savings
    print(f"total hemat ${savings:.2f}/bln = ${savings * 12:.2f}/tahun "
          f"({savings / total:.1%} dari tagihan); tagihan baru "
          f"${total - savings:.2f}/bln")

    # Tag wajib: sumber daya tanpa tag lengkap harus terdeteksi.
    untagged = [r["name"] for r in RESOURCES
                if not REQUIRED_TAGS.issubset(r["tags"])]
    assert untagged == ["log storage (retensi 90 hari)"], untagged
    print(f"\ntag tidak lengkap terdeteksi: {untagged} "
          f"(wajib: {sorted(REQUIRED_TAGS)})")

    # Budget alert: tagihan kini 435 > budget 400 -> alert 100% menyala;
    # setelah hemat 337,47 < 80% budget? 80% = 320 -> masih alert 80%.
    for label, spend in [("kini", total), ("setelah hemat", total - savings)]:
        pct = spend / MONTHLY_BUDGET
        level = "100% KRITIS" if pct >= 1 else "80% PERINGATAN" if pct >= 0.8 else "aman"
        print(f"budget alert {label}: ${spend:.2f} = {pct:.1%} dari "
              f"${MONTHLY_BUDGET:.0f} -> {level}")
    assert total / MONTHLY_BUDGET >= 1.0
    assert 0.8 <= (total - savings) / MONTHLY_BUDGET < 1.0
    print("PASS lesson-524-biaya-cloud")
    return 0


if __name__ == "__main__":
    sys.exit(main())
