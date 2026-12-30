"""Meja keputusan error budget OTP (stdlib).

SLO 99,9% OTP terkirim <=60 detik / 30 hari, volume perkiraan 3.000.000.
Hari ke-12: 1.200.000 request, 2.400 buruk. Gangguan operator: error
global kini 0,8%, satu operator gagal 4%.
"""

def analysis(total_est=3_000_000, slo=0.999, seen=1_200_000, bad=2_400,
             days_elapsed=12, days_total=30, current_error=0.008):
    sli = 1 - bad / seen
    budget_total = (1 - slo) * total_est
    used, remaining = bad, budget_total - bad
    ideal_used_by_now = budget_total * days_elapsed / days_total
    burn_vs_ideal = used / ideal_used_by_now
    bad_per_day = bad / days_elapsed
    days_until_exhausted = remaining / bad_per_day if bad_per_day else float("inf")
    current_burn = current_error / (1 - slo)
    return {"sli_pct": sli * 100, "budget_total": budget_total, "used": used,
            "remaining": remaining, "used_pct": used / budget_total * 100,
            "burn_vs_ideal": burn_vs_ideal, "bad_per_day": bad_per_day,
            "days_until_exhausted": days_until_exhausted,
            "current_burn": current_burn}


def main() -> None:
    a = analysis()
    assert abs(a["sli_pct"] - 99.8) < 1e-9
    assert abs(a["budget_total"] - 3_000) < 1e-6 and abs(a["remaining"] - 600) < 1e-6
    assert abs(a["used_pct"] - 80.0) < 1e-9
    assert abs(a["burn_vs_ideal"] - 2.0) < 1e-9, "40% waktu, 80% budget"
    assert a["bad_per_day"] == 200 and abs(a["days_until_exhausted"] - 3.0) < 1e-9
    assert abs(a["current_burn"] - 8.0) < 1e-9, "error 0,8% vs jatah 0,1%"
    # Segmen operator 4% gagal = SLI segmen 96%, jauh di bawah SLO walau
    # agregat global terlihat lebih baik.
    assert 1 - 0.04 < 0.999
    decision = "TUNDA rilis login sosial sampai burn < 1x dan sisa budget pulih"
    print(f"SLI kini={a['sli_pct']:.1f}% (SLO 99,9%) | budget total={a['budget_total']:.0f} "
          f"terpakai={a['used']} ({a['used_pct']:.0f}%) sisa={a['remaining']:.0f}")
    print(f"burn vs ideal={a['burn_vs_ideal']:.1f}x | buruk/hari={a['bad_per_day']:.0f} "
          f"-> budget habis ±{a['days_until_exhausted']:.0f} hari bila laju sama")
    print(f"burn saat gangguan={a['current_burn']:.0f}x (error global 0,8%)")
    print(decision)
    print("OK 507-r3: tabel kuantitatif dan keputusan terverifikasi assert")


if __name__ == "__main__":
    main()
