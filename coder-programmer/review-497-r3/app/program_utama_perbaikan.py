"""Program utama versi PERBAIKAN.

Path berbasis lokasi program (__file__), folder output dibuat otomatis.
Jalan dari cwd mana pun dan walau folder output belum ada.
"""
from pathlib import Path

from pesan import sapaan

BASE = Path(__file__).resolve().parent


def main() -> None:
    folder = BASE / "output"
    folder.mkdir(parents=True, exist_ok=True)
    tujuan = folder / "hasil.txt"
    tujuan.write_text(sapaan("dunia") + "\n", encoding="utf-8")
    print(f"tertulis: {tujuan}")


if __name__ == "__main__":
    main()
