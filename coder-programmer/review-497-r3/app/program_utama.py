"""Program utama versi ASLI: path output relatif terhadap cwd."""
from pathlib import Path

from pesan import sapaan


def main() -> None:
    tujuan = Path("output/hasil.txt")  # relatif: bergantung cwd, bukan lokasi program
    tujuan.write_text(sapaan("dunia") + "\n", encoding="utf-8")
    print(f"tertulis: {tujuan}")


if __name__ == "__main__":
    main()
