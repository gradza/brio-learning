"""Latihan PR siap review: perbaikan kecil + self-review (stdlib).

Issue latihan: format_rupiah(-1500) menghasilkan 'Rp-1.500' dan nilai
non-angka lolos diam-diam. Catatan jujur: ini repo latihan lokal; tidak ada
PR yang benar-benar dikirim ke GitHub dalam sesi ini.
"""

def format_rupiah(amount) -> str:
    if isinstance(amount, bool) or not isinstance(amount, (int, float)):
        raise TypeError("amount harus angka")
    sign = "-" if amount < 0 else ""
    whole = int(abs(amount))
    grouped = f"{whole:,}".replace(",", ".")
    return f"{sign}Rp{grouped}"


def classify_diff(changed_files, allowed_prefixes):
    """Pisahkan file relevan issue dari noise formatter/file tak terkait."""
    relevant = [f for f in changed_files if f.startswith(allowed_prefixes)]
    noise = [f for f in changed_files if f not in relevant]
    return relevant, noise


def main() -> None:
    # Reproduksi sebelum perbaikan: 'Rp-1.500' (tanda minus di tempat salah).
    assert format_rupiah(1500000) == "Rp1.500.000"
    assert format_rupiah(-1500) == "-Rp1.500"
    assert format_rupiah(0) == "Rp0"
    # Kasus tepi dari self-review #1: bool adalah subclass int di Python.
    for bad in (True, "1500", None):
        try:
            format_rupiah(bad)
        except TypeError:
            pass
        else:
            raise AssertionError(f"{bad!r} harus ditolak")
    # Self-review #2: diff hanya file relevan; noise formatter dikembalikan.
    relevant, noise = classify_diff(
        ["src/format.py", "tests/test_format.py", "src/unrelated_a.py",
         "src/unrelated_b.py", "README.md"],
        ("src/format.py", "tests/test_format.py"))
    assert relevant == ["src/format.py", "tests/test_format.py"]
    assert len(noise) == 3, "file tak terkait harus dikeluarkan dari PR"
    print("test format_rupiah: 6 kasus lulus (termasuk negatif, nol, bool, string, None)")
    print(f"diff relevan: {relevant}; noise dikembalikan: {noise}")
    print("OK 511-r2: perbaikan, kasus tepi self-review, kebersihan diff — assert lulus")


if __name__ == "__main__":
    main()
