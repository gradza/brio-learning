"""Modul lokal yang wajib ikut ter-deploy bersama app.py."""


def greeting(name: str, mode: str) -> str:
    return f"Halo {name}, mode={mode}"
