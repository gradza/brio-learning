"""Program kecil: modul lokal + config, path relatif terhadap berkas ini.

Sengaja TIDAK memakai path relatif cwd, supaya bisa dijalankan dari
direktori mana pun (uji mesin bersih / direktori berbeda).
"""
import json
from pathlib import Path

from helper import greeting  # dependensi lokal: harus ikut deploy

BASE = Path(__file__).resolve().parent


def main() -> None:
    config = json.loads((BASE / "config.json").read_text(encoding="utf-8"))
    print(greeting(config["name"], config["mode"]))


if __name__ == "__main__":
    main()
