"""Unit test vs widget test simulasi Python (lesson 602).

Substitusi jujur: tidak ada Flutter/emulator. Unit test = fungsi murni
validasi email. Widget test = simulasi pohon widget sederhana (tombol +
teks) yang di-"pump", diketuk, lalu teksnya diperiksa — meniru pola
tester.tap + pump + expect di Flutter. Waktu keduanya diukur perf_counter.
"""
import re
import time

# ---------- Unit: logika murni ----------
POLA_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")


def email_valid(email: str) -> bool:
    return bool(POLA_EMAIL.match(email.strip()))


def unit_test_email() -> None:
    assert email_valid("[EMAIL-REDACTED]")
    assert email_valid("[EMAIL-REDACTED]")
    assert not email_valid("")
    assert not email_valid("tanpa-at.com")
    assert not email_valid("a@b")
    assert not email_valid("spasi [EMAIL-REDACTED]")


# ---------- Widget: simulasi UI ----------
class TombolSapa:
    """Widget tombol: teks berubah setelah diketuk (setState simulasi)."""

    def __init__(self) -> None:
        self.teks = "Ketuk saya"
        self.jumlah_ketuk = 0
        self._kotor = True  # perlu pump/render ulang

    def ketuk(self) -> None:
        self.jumlah_ketuk += 1
        self.teks = f"Halo! ({self.jumlah_ketuk}x)"
        self._kotor = True

    def pump(self) -> str:
        """Render ulang satu frame; mengembalikan teks yang terlihat pengguna."""
        self._kotor = False
        return self.teks


def widget_test_tombol() -> None:
    widget = TombolSapa()
    assert widget.pump() == "Ketuk saya"          # tampilan awal
    widget.ketuk()                                 # tester.tap(...)
    assert widget.pump() == "Halo! (1x)"           # expect teks berubah
    widget.ketuk()
    assert widget.pump() == "Halo! (2x)"


def ukur(fn, ulangan: int = 2000) -> float:
    mulai = time.perf_counter()
    for _ in range(ulangan):
        fn()
    return (time.perf_counter() - mulai) / ulangan * 1e6  # mikrodetik/run


def main() -> None:
    unit_test_email()
    widget_test_tombol()
    t_unit = ukur(unit_test_email)
    t_widget = ukur(widget_test_tombol)
    print(f"PASS lesson-602: unit test email OK ({t_unit:.1f} us/run), "
          f"widget test tombol OK ({t_widget:.1f} us/run), "
          f"rasio widget/unit = {t_widget / t_unit:.2f}x")
    print("Catatan: di Flutter asli selisih jauh lebih besar (widget test "
          "mem-pump pohon widget + frame; unit test logika murni). "
          "Di simulasi Python ini keduanya sama-sama murah.")


if __name__ == "__main__":
    main()
