#!/usr/bin/env python3
"""L9 Ronde 2 — Semantik wildcard: tiga rumusan scope, satu matriks aset.

Pertanyaan: apa bedanya "*.contoh-lab.com", "contoh-lab.com" (apex saja),
dan "*.contoh-lab.com + contoh-lab.com"? Plus jebakan nama mirip.
Dipakai untuk menguji hipotesis: wildcard SATU level tidak pernah mencakup
apex dan tidak pernah mencakup multi-level.
"""
from scope_r1 import _match

WORDINGS = {
    "A: *.contoh-lab.com saja": ["*.contoh-lab.com"],
    "B: contoh-lab.com saja (apex)": ["contoh-lab.com"],
    "C: *.contoh-lab.com + contoh-lab.com": ["*.contoh-lab.com", "contoh-lab.com"],
}

ASSETS = [
    "contoh-lab.com",
    "api.contoh-lab.com",
    "app.contoh-lab.com",
    "deep.app.contoh-lab.com",
    "a.b.c.contoh-lab.com",
    "contoh-lab.com.evil.com",
    "contohlab.com",
    "api-contoh-lab.com",
    "API.CONTOH-LAB.COM",  # case-insensitivity
]

if __name__ == "__main__":
    print("Matriks: baris = aset, kolom = rumusan scope (IN = in-scope)")
    header = "aset".ljust(28) + "".join(w.ljust(34) for w in WORDINGS)
    print(header)
    for asset in ASSETS:
        row = asset.ljust(28)
        for patterns in WORDINGS.values():
            hit = any(_match(p, asset) for p in patterns)
            row += ("IN-SCOPE" if hit else "out").ljust(34)
        print(row)
    print()
    # Hipotesis pra-registrasi (dicatat SEBELUM run, diverifikasi oleh output):
    # 1. apex hanya IN di B dan C, bukan A.  2. multi-level selalu out di ketiganya.
    # 3. lookalike selalu out.  4. case-insensitive: API.CONTOH-LAB.COM IN di A dan C.
    checks = [
        ("apex hanya B,C", not any(_match(p, "contoh-lab.com") for p in WORDINGS["A: *.contoh-lab.com saja"])
         and any(_match(p, "contoh-lab.com") for p in WORDINGS["B: contoh-lab.com saja (apex)"])),
        ("multi-level selalu out", all(not any(_match(p, a) for p in ps)
         for a in ("deep.app.contoh-lab.com", "a.b.c.contoh-lab.com") for ps in WORDINGS.values())),
        ("lookalike selalu out", all(not any(_match(p, a) for p in ps)
         for a in ("contoh-lab.com.evil.com", "contohlab.com", "api-contoh-lab.com") for ps in WORDINGS.values())),
        ("case-insensitive", any(_match(p, "API.CONTOH-LAB.COM") for p in WORDINGS["A: *.contoh-lab.com saja"])),
    ]
    for name, ok in checks:
        print(f"[{'OK ' if ok else 'FAIL'}] hipotesis: {name}")
    assert all(ok for _, ok in checks)
    print("4/4 hipotesis cocok")
