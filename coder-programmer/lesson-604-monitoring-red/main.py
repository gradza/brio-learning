"""Monitoring RED + alert berbasis gejala (lesson 604).

Layanan contoh: API pembayaran. Tiga metrik RED:
  Rate     = request/detik
  Errors   = rasio request gagal (5xx)
  Duration = latensi p95 (detik)
Alert menyala hanya bila error-rate > ambang SELAMA durasi minimum
berturut-turut — lonjakan sesaat tidak membangunkan siapa pun.
"""

AMBANG_ERROR = 0.05      # 5% request gagal
DURASI_MIN_MENIT = 3     # harus bertahan 3 menit berturut-turut


def evaluasi(deret: list[dict]) -> list[int]:
    """Kembalikan menit-menit saat alert menyala (menit ke-3 pelanggaran dst)."""
    menyala, berturut = [], 0
    for titik in deret:
        if titik["error_rate"] > AMBANG_ERROR:
            berturut += 1
            if berturut >= DURASI_MIN_MENIT:
                menyala.append(titik["menit"])
        else:
            berturut = 0
    return menyala


def ringkas_red(deret: list[dict]) -> dict:
    n = len(deret)
    return {
        "rate_rps_rata2": round(sum(d["rate"] for d in deret) / n, 1),
        "error_rate_rata2": round(sum(d["error_rate"] for d in deret) / n, 4),
        "duration_p95_maks_s": max(d["duration_p95"] for d in deret),
    }


def main() -> None:
    # Skenario A: lonjakan sesaat 1 menit (deploy/restart) -> TIDAK menyala.
    lonjakan = [
        {"menit": m, "rate": 120, "error_rate": e, "duration_p95": 0.30}
        for m, e in enumerate([0.01, 0.02, 0.20, 0.01, 0.01])
    ]
    assert evaluasi(lonjakan) == [], "alert tidak boleh menyala pada lonjakan sesaat"

    # Skenario B: error bertahan 5 menit -> menyala mulai menit ke-3 pelanggaran.
    insiden = [
        {"menit": m, "rate": 118, "error_rate": e, "duration_p95": d}
        for m, (e, d) in enumerate([
            (0.01, 0.30), (0.08, 0.90), (0.12, 1.40),
            (0.15, 1.80), (0.11, 1.20), (0.02, 0.35),
        ])
    ]
    menyala = evaluasi(insiden)
    assert menyala == [3, 4], menyala

    # Skenario C: tepat di ambang (tidak >) -> tidak menyala.
    di_ambang = [
        {"menit": m, "rate": 100, "error_rate": 0.05, "duration_p95": 0.4}
        for m in range(6)
    ]
    assert evaluasi(di_ambang) == []

    print(f"PASS lesson-604: lonjakan sesaat tidak menyala; insiden menyala "
          f"di menit {menyala}; RED insiden {ringkas_red(insiden)}; "
          f"ambang error>{AMBANG_ERROR:.0%} selama {DURASI_MIN_MENIT} menit")


if __name__ == "__main__":
    main()
