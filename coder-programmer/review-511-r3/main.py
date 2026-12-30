"""Self-review seperti maintainer, putaran 3 (stdlib).

Perubahan kecil lanjutan dari ronde 2: format_rupiah kini juga menangani
desimal secara eksplisit (pembulatan bankir dihindari, pakai ROUND_HALF_UP)
— menutup komentar self-review #3 ronde sebelumnya. Maksimal ~20 baris logika.
Catatan jujur: latihan lokal, tidak ada PR GitHub yang dikirim.
"""
from decimal import Decimal, ROUND_HALF_UP


def format_rupiah(amount) -> str:
    if isinstance(amount, bool) or not isinstance(amount, (int, float, Decimal)):
        raise TypeError("amount harus angka")
    rounded = int(Decimal(str(amount)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    sign = "-" if rounded < 0 else ""
    return f"{sign}Rp{abs(rounded):,}".replace(",", ".")


def before(amount):  # perilaku lama untuk catatan reproduksi
    return f"Rp{int(amount):,}".replace(",", ".")


def main() -> None:
    # Sebelum: minus salah tempat, desimal dipotong diam-diam.
    assert before(-1500) == "Rp-1.500" and before(1500.75) == "Rp1.500"
    # Sesudah
    assert format_rupiah(-1500) == "-Rp1.500"
    assert format_rupiah(1500.75) == "Rp1.501"   # HALF_UP eksplisit
    assert format_rupiah(1500.5) == "Rp1.501"
    assert format_rupiah(0) == "Rp0"
    assert format_rupiah(Decimal("2500000")) == "Rp2.500.000"
    for bad in (True, "1500", None):
        try:
            format_rupiah(bad)
        except TypeError:
            pass
        else:
            raise AssertionError(f"{bad!r} harus ditolak")
    print("sebelum: Rp-1.500 / Rp1.500 (desimal terpotong)")
    print("sesudah: -Rp1.500 / Rp1.501 (HALF_UP) — 8 kasus lulus")
    print("OK 511-r3: satu tujuan perubahan, edge case tertutup — assert lulus")


if __name__ == "__main__":
    main()
