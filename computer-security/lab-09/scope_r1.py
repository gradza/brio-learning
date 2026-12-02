#!/usr/bin/env python3
"""L9 Ronde 1 — Scope checker: klasifikasi aset terhadap scope program fiktif.

Scope program "contoh-lab" (dari codeExample L9):
  In-scope : *.contoh-lab.com, api.contoh-lab.com
  Out-of-scope: blog.contoh.com, layanan pihak ketiga
  Dilarang  : DoS, social engineering, mengakses data pengguna nyata
  Dampak diterima: kebocoran data, RCE, pengambilalihan akun

Aturan wildcard yang dipakai: *.contoh-lab.com mencakup TEPAT SATU label
(sub.contoh-lab.com) — bukan apex (contoh-lab.com) dan bukan multi-level
(a.b.contoh-lab.com). Ini mengikuti semantik wildcard DNS/TLS yang umum.
"""
import re

SCOPE = {
    "program": "contoh-lab (fiktif, dari codeExample L9)",
    "in_scope": ["*.contoh-lab.com", "api.contoh-lab.com"],
    "out_of_scope": ["blog.contoh.com", "layanan pihak ketiga"],
    "dilarang": ["DoS", "social engineering", "mengakses data pengguna nyata"],
    "dampak_diterima": ["kebocoran data", "RCE", "pengambilalihan akun"],
}


def _match(pattern: str, asset: str) -> bool:
    asset = asset.lower().strip()
    pattern = pattern.lower().strip()
    if pattern.startswith("*."):
        suffix = pattern[1:]  # ".contoh-lab.com"
        if not asset.endswith(suffix):
            return False
        prefix = asset[: -len(suffix)]
        return prefix != "" and "." not in prefix  # tepat satu label
    return asset == pattern


def classify(asset: str) -> str:
    if any(_match(p, asset) for p in SCOPE["in_scope"]):
        return "IN-SCOPE"
    return "OUT-OF-SCOPE"


if __name__ == "__main__":
    cases = [
        # (aset, ekspektasi, alasan)
        ("api.contoh-lab.com", "IN-SCOPE", "tercantum eksplisit"),
        ("app.contoh-lab.com", "IN-SCOPE", "dicakup wildcard satu level"),
        ("shop.contoh-lab.com", "IN-SCOPE", "dicakup wildcard satu level"),
        ("contoh-lab.com", "OUT-OF-SCOPE", "apex TIDAK dicakup *.contoh-lab.com"),
        ("deep.app.contoh-lab.com", "OUT-OF-SCOPE", "wildcard hanya satu level"),
        ("blog.contoh.com", "OUT-OF-SCOPE", "domain berbeda + tercantum out-of-scope"),
        ("contoh-lab.com.evil.com", "OUT-OF-SCOPE", "suffix attack — domain lain"),
        ("contohlab.com", "OUT-OF-SCOPE", "nama mirip, domain berbeda"),
        ("api-contoh-lab.com", "OUT-OF-SCOPE", "nama mirip, domain berbeda"),
        ("staging.contoh-lab.com", "IN-SCOPE", "wildcard mencakup staging (catatan: bila program mengecualikan staging, harus tertulis)"),
    ]
    print("Program:", SCOPE["program"])
    print("In-scope:", ", ".join(SCOPE["in_scope"]))
    print()
    n_ok = 0
    for asset, expected, why in cases:
        got = classify(asset)
        ok = got == expected
        n_ok += ok
        print(f"[{'OK ' if ok else 'FAIL'}] {asset:28s} -> {got:13s} (harap {expected:13s}) {why}")
    print(f"\n{n_ok}/{len(cases)} klasifikasi sesuai ekspektasi")
    assert n_ok == len(cases)
