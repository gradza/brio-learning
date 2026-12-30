"""Audit error budget & keputusan rilis (stdlib).

SLO 99,6% sukses <800ms / 30 hari. 4.000.000 request, 18.000 buruk.
24 jam terakhir: 200.000 request, 2.000 buruk.
"""

def audit(total=4_000_000, bad=18_000, slo=0.996,
          total_24h=200_000, bad_24h=2_000):
    sli = 1 - bad / total
    allowed_bad = (1 - slo) * total
    used_pct = bad / allowed_bad * 100
    remaining = allowed_bad - bad
    burn_24h = (bad_24h / total_24h) / (1 - slo)
    return {"sli_pct": sli * 100, "allowed_bad": allowed_bad,
            "used_pct": used_pct, "remaining_bad": remaining,
            "burn_24h": burn_24h, "slo_met": sli >= slo}


def release_decision(a, needs_db_migration=True):
    # Budget habis + burn >1 + migrasi DB (sulit di-rollback) -> tunda.
    if a["remaining_bad"] <= 0 and a["burn_24h"] > 1:
        return "TUNDA rilis penuh dan canary bermigrasi; prioritaskan keandalan"
    if a["used_pct"] > 75:
        return "Rilis terbatas feature-flag/canary kecil dengan kriteria rollback ketat"
    return "Rilis penuh boleh dengan monitoring burn rate"


def main() -> None:
    a = audit()
    assert abs(a["sli_pct"] - 99.55) < 1e-9, a
    assert abs(a["allowed_bad"] - 16_000) < 1e-6
    assert abs(a["used_pct"] - 112.5) < 1e-9
    assert abs(a["remaining_bad"] - (-2_000)) < 1e-6
    assert abs(a["burn_24h"] - 2.5) < 1e-9
    assert a["slo_met"] is False, "99,55% < SLO 99,6%"
    decision = release_decision(a)
    assert decision.startswith("TUNDA")
    # Skenario sehat sebagai pembanding logika keputusan
    healthy = audit(bad=4_000, bad_24h=400)
    assert healthy["slo_met"] and release_decision(healthy).startswith("Rilis penuh")
    print(f"SLI 30 hari={a['sli_pct']:.2f}% (SLO 99,60%) -> TIDAK tercapai")
    print(f"budget diizinkan={a['allowed_bad']:.0f} buruk, terpakai={a['used_pct']:.1f}%, "
          f"sisa={a['remaining_bad']:.0f}")
    print(f"burn rate 24 jam={a['burn_24h']:.1f}x (laju buruk 1,0% vs jatah 0,4%)")
    print(f"keputusan Jumat 16.30: {decision}")
    print("OK 507-r2: hitungan dan logika keputusan terverifikasi assert")


if __name__ == "__main__":
    main()
