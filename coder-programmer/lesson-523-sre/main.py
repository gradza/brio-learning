"""SRE: SLI, SLO 30 hari, error budget, simulator budget terbakar.

SLI = proporsi request sukses (non-5xx, < 500 ms). SLO 99,9% per 30 hari.
Error budget = sisa kegagalan yang diizinkan sebelum SLO dilanggar.
Simulator: berapa lama budget habis pada burn rate tertentu, dan kapan
alert (burn rate 2x selama 1 jam) harus menyala.
"""
import sys

SLO = 0.999            # 99,9%
WINDOW_DAYS = 30
REQUESTS_PER_DAY = 1_000_000


def error_budget() -> dict:
    minutes = WINDOW_DAYS * 24 * 60
    total_requests = REQUESTS_PER_DAY * WINDOW_DAYS
    return {
        "window_minutes": minutes,
        "allowed_downtime_minutes": minutes * (1 - SLO),
        "total_requests": total_requests,
        "allowed_failed_requests": int(total_requests * (1 - SLO)),
    }


def burn(rate_multiplier: float, hours: float, budget: dict) -> float:
    """Fraksi error budget yang terbakar pada burn rate x selama `hours` jam.

    Burn rate 1x = menghabiskan budget tepat dalam jendela SLO (30 hari).
    """
    window_hours = WINDOW_DAYS * 24
    return rate_multiplier * hours / window_hours


def main() -> int:
    b = error_budget()
    # 30 hari = 43.200 menit; 0,1% = 43,2 menit downtime yang diizinkan.
    assert b["window_minutes"] == 43_200
    assert abs(b["allowed_downtime_minutes"] - 43.2) < 1e-9
    assert b["allowed_failed_requests"] == 30_000
    print(f"SLO {SLO:.1%} / {WINDOW_DAYS} hari, {REQUESTS_PER_DAY:,} req/hari")
    print(f"error budget: {b['allowed_downtime_minutes']:.1f} menit downtime "
          f"atau {b['allowed_failed_requests']:,} request gagal")

    # Skenario A: insiden 30 menit error rate 50% pada 1 jt req/hari
    # (~41.667 req/jam) -> ~10.417 request gagal = 34,7% budget.
    failed = REQUESTS_PER_DAY / 24 * 0.5 * 0.5
    frac = failed / b["allowed_failed_requests"]
    assert 0.34 < frac < 0.35, frac
    print(f"insiden 30 mnt @50% error: {failed:,.0f} req gagal "
          f"= {frac:.1%} error budget terbakar")

    # Skenario B: burn rate 2x terus-menerus menghabiskan budget dalam 15 hari;
    # alert cepat (2x selama 1 jam) membakar 2/720 = 0,28% budget.
    assert abs(burn(2, 15 * 24, b) - 1.0) < 1e-9
    assert abs(burn(2, 1, b) - 2 / 720) < 1e-12
    print("burn 2x: budget habis dalam 15 hari; alert 1 jam @2x "
          f"membakar {burn(2, 1, b):.2%} budget -> layak paging")

    # Skenario C: burn 0,5x aman, hanya 50% budget terpakai sebulan.
    assert abs(burn(0.5, WINDOW_DAYS * 24, b) - 0.5) < 1e-9
    print("burn 0,5x: 50% budget sebulan -> rilis fitur boleh jalan")
    print("PASS lesson-523-sre")
    return 0


if __name__ == "__main__":
    sys.exit(main())
